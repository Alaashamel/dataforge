"""DuckDB profiling adapter — out-of-core profiling for large datasets.

This adapter implements the ProfilerEngine protocol using DuckDB
as the computation engine. It supports CSV, Parquet, and SQL queries
without loading the entire dataset into memory.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import duckdb
from dataforge.core.dataset import Dataset
from dataforge.core.issue import Issue
from dataforge.core.profile import ColumnProfile, Profile
from dataforge.core.result import Result
from dataforge.core.schema import FieldSchema, FieldType, Schema
from dataforge.core.severity import Severity

logger = logging.getLogger(__name__)


def _infer_field_type(duckdb_type: str) -> str:
    type_lower = duckdb_type.lower()
    if "int" in type_lower:
        return str(FieldType.INTEGER.value)
    if "float" in type_lower or "double" in type_lower or "decimal" in type_lower:
        return str(FieldType.FLOAT.value)
    if "bool" in type_lower:
        return str(FieldType.BOOLEAN.value)
    if "timestamp" in type_lower or "date" in type_lower:
        return str(FieldType.DATETIME.value)
    if "varchar" in type_lower or "text" in type_lower or "string" in type_lower:
        return str(FieldType.STRING.value)
    return str(FieldType.UNKNOWN.value)


def _infer_schema(conn: duckdb.DuckDBPyConnection, table_name: str) -> Schema:
    fields = []
    query = (
        "SELECT column_name, data_type, is_nullable "
        "FROM information_schema.columns WHERE table_name = ?"
    )
    rows = conn.execute(query, [table_name]).fetchall()
    for col_name, data_type, is_nullable in rows:
        field_type = _infer_field_type(data_type)
        fields.append(
            FieldSchema(
                name=col_name, field_type=field_type, nullable=bool(is_nullable)
            )
        )
    return Schema(fields=fields)


def _compute_numeric_stats(
    conn: duckdb.DuckDBPyConnection, table_name: str, col: str
) -> dict[str, Any]:
    stats: dict[str, Any] = {}
    try:
        stats["min"] = float(
            conn.execute(f"SELECT MIN({col}) FROM {table_name}").fetchone()[0]
        )
        stats["max"] = float(
            conn.execute(f"SELECT MAX({col}) FROM {table_name}").fetchone()[0]
        )
        stats["mean"] = float(
            conn.execute(f"SELECT AVG({col}) FROM {table_name}").fetchone()[0]
        )
        stats["median"] = float(
            conn.execute(
                f"SELECT APPROXIMATE_MEDIAN({col}) FROM {table_name}"
            ).fetchone()[0]
        )
        stats["std"] = float(
            conn.execute(f"SELECT STDDEV({col}) FROM {table_name}").fetchone()[0]
        )
        stats["variance"] = float(
            conn.execute(f"SELECT VARIANCE({col}) FROM {table_name}").fetchone()[0]
        )
        quantiles = conn.execute(
            f"SELECT APPROXIMATE_QUANTILE({col}, ARRAY[0.25, 0.5, 0.75]) "
            f"FROM {table_name}"
        ).fetchone()[0]
        stats["quantiles"] = {str(i): float(q) for i, q in enumerate(quantiles)}
    except Exception as exc:
        logger.warning("Failed to compute numeric stats for %s: %s", col, exc)
    return stats


def _compute_categorical_stats(
    conn: duckdb.DuckDBPyConnection, table_name: str, col: str, row_count: int
) -> dict[str, Any]:
    stats: dict[str, Any] = {}
    try:
        unique_count = conn.execute(
            f"SELECT COUNT(DISTINCT {col}) FROM {table_name}"
        ).fetchone()[0]
        stats["unique_count"] = int(unique_count)
        stats["unique_percentage"] = (
            round((stats["unique_count"] / row_count) * 100.0, 2)
            if row_count > 0
            else 0.0
        )
        top_values = conn.execute(
            f"SELECT {col} as value, COUNT(*) as cnt FROM {table_name} "
            f"GROUP BY {col} ORDER BY cnt DESC LIMIT 10"
        ).fetchall()
        stats["top_values"] = {str(row[0]): int(row[1]) for row in top_values}
        stats["top_values_percentage"] = {
            str(row[0]): round((row[1] / row_count) * 100.0, 2) for row in top_values
        }
    except Exception as exc:
        logger.warning("Failed to compute categorical stats for %s: %s", col, exc)
    return stats


def _detect_issues(
    conn: duckdb.DuckDBPyConnection,
    table_name: str,
    schema: Schema,
    column_profiles: dict[str, ColumnProfile],
) -> list[Issue]:
    issues: list[Issue] = []
    row_count = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]

    for field in schema.fields:
        profile = column_profiles.get(field.name)
        if profile is None:
            continue

        if profile.null_percentage > 50.0:
            issues.append(
                Issue(
                    code="PROF-NULL-001",
                    severity=Severity.HIGH.value,
                    title=f"High null count in '{field.name}'",
                    description=(
                        f"Column '{field.name}' has "
                        f"{profile.null_percentage}% null values."
                    ),
                    evidence={
                        "null_count": profile.null_count,
                        "null_percentage": profile.null_percentage,
                    },
                    recommendation=(
                        "Investigate why this column has so many missing values."
                    ),
                    affected_columns=[field.name],
                    affected_rows=profile.null_count,
                )
            )

        if profile.unique_count == 1 and row_count > 1:
            issues.append(
                Issue(
                    code="PROF-CONST-001",
                    severity=Severity.MEDIUM.value,
                    title=f"Constant column '{field.name}'",
                    description=f"Column '{field.name}' has only one unique value.",
                    evidence={"unique_count": 1},
                    recommendation="Consider removing this column.",
                    affected_columns=[field.name],
                )
            )

        if (
            profile.unique_count <= 3
            and row_count > 100
            and profile.unique_percentage < 5.0
        ):
            issues.append(
                Issue(
                    code="PROF-NEARCONST-001",
                    severity=Severity.LOW.value,
                    title=f"Near-constant column '{field.name}'",
                    description=(
                        f"Column '{field.name}' has only "
                        f"{profile.unique_count} unique values "
                        f"({profile.unique_percentage}%)."
                    ),
                    evidence={
                        "unique_count": profile.unique_count,
                        "unique_percentage": profile.unique_percentage,
                    },
                    recommendation="Review if this column provides predictive value.",
                    affected_columns=[field.name],
                )
            )

    duplicate_rows = conn.execute(
        f"SELECT COUNT(*) FROM (SELECT * FROM {table_name} GROUP BY ALL "
        f"HAVING COUNT(*) > 1) t"
    ).fetchone()[0]
    if duplicate_rows > 0:
        issues.append(
            Issue(
                code="PROF-DUP-001",
                severity=Severity.MEDIUM.value,
                title="Duplicate rows detected",
                description=f"Dataset contains {duplicate_rows} duplicate rows.",
                evidence={"duplicate_count": int(duplicate_rows)},
                recommendation="Remove or investigate duplicate rows.",
                affected_columns=[],
                affected_rows=int(duplicate_rows),
            )
        )

    return issues


class DuckDBProfiler:
    """DuckDB-based profiling engine for out-of-core analysis.

    Analyzes large datasets using DuckDB without loading them entirely
    into memory. Supports CSV, Parquet, and SQL queries.

    Example:
        profiler = DuckDBProfiler.from_file("large_dataset.parquet")
        result = profiler.profile()
        if result.success:
            print(result.value)
    """

    def __init__(
        self, conn: duckdb.DuckDBPyConnection, table_name: str, dataset: Dataset
    ) -> None:
        self._conn = conn
        self._table_name = table_name
        self._dataset = dataset

    @classmethod
    def from_file(cls, path: str, **options: Any) -> DuckDBProfiler:
        """Create a profiler from a file path.

        Supports CSV and Parquet formats based on file extension.

        Args:
            path: Path to the data file.
            **options: Additional options passed to DuckDB.
        """
        path_obj = Path(path)
        suffix = path_obj.suffix.lower()
        table_name = "dataforge_table"

        conn = duckdb.connect()
        if suffix == ".csv":
            conn.execute(
                "CREATE TABLE ? AS SELECT * FROM read_csv_auto(?)",
                [table_name, str(path_obj)],
            )
        elif suffix in (".parquet", ".pq"):
            conn.execute(
                "CREATE TABLE ? AS SELECT * FROM read_parquet(?)",
                [table_name, str(path_obj)],
            )
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

        schema = _infer_schema(conn, table_name)
        row_count = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        dataset = Dataset(
            schema=schema,
            row_count=row_count,
            column_count=len(schema.fields),
            metadata={
                "source_path": str(path_obj),
                "format": suffix.lstrip("."),
                "engine": "duckdb",
            },
        )
        return cls(conn=conn, table_name=table_name, dataset=dataset)

    def profile(self) -> Result[Profile]:
        """Profile the dataset and return a Profile."""
        conn = self._conn
        table_name = self._table_name
        dataset = self._dataset
        row_count = dataset.row_count

        column_profiles: dict[str, ColumnProfile] = {}

        for field in dataset.schema.fields:
            col = field.name
            null_count = conn.execute(
                f"SELECT COUNT(*) FROM {table_name} WHERE {col} IS NULL"
            ).fetchone()[0]
            null_percentage = round(
                (null_count / row_count) * 100.0, 2
            ) if row_count > 0 else 0.0
            unique_count = conn.execute(
                f"SELECT COUNT(DISTINCT {col}) FROM {table_name}"
            ).fetchone()[0]
            unique_percentage = round(
                (unique_count / row_count) * 100.0, 2
            ) if row_count > 0 else 0.0

            statistics: dict[str, Any] = {}

            if field.field_type in (FieldType.INTEGER.value, FieldType.FLOAT.value):
                statistics = _compute_numeric_stats(conn, table_name, col)
            elif field.field_type in (
                FieldType.STRING.value,
                FieldType.CATEGORICAL.value,
            ):
                statistics = _compute_categorical_stats(
                    conn, table_name, col, row_count
                )

            column_profiles[col] = ColumnProfile(
                name=col,
                field_type=field.field_type,
                null_count=null_count,
                null_percentage=null_percentage,
                unique_count=unique_count,
                unique_percentage=unique_percentage,
                statistics=statistics,
            )

        issues = _detect_issues(conn, table_name, dataset.schema, column_profiles)

        profile = Profile(
            dataset=dataset,
            columns=column_profiles,
            global_statistics={
                "row_count": row_count,
                "column_count": len(dataset.schema.fields),
            },
            issues=issues,
            metadata={"engine": "duckdb", "engine_version": duckdb.__version__},
        )

        return Result.ok(profile)

    def close(self) -> None:
        """Close the DuckDB connection."""
        self._conn.close()
