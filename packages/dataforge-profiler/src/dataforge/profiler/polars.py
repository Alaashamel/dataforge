"""Polars profiling adapter — analyzes Polars DataFrames.

This adapter implements the ProfilerEngine protocol using Polars
as the computation engine. It supports CSV, Parquet, and in-memory
DataFrames.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import polars as pl
from dataforge.core.dataset import Dataset
from dataforge.core.issue import Issue
from dataforge.core.profile import ColumnProfile, Profile
from dataforge.core.result import Result
from dataforge.core.schema import FieldSchema, FieldType, Schema
from dataforge.core.severity import Severity

logger = logging.getLogger(__name__)


def _infer_field_type(dtype: pl.DataType) -> str:
    """Infer DataForge FieldType from a Polars dtype."""
    if dtype.is_integer():
        return str(FieldType.INTEGER.value)
    elif dtype.is_float():
        return str(FieldType.FLOAT.value)
    elif dtype.is_temporal():
        return str(FieldType.DATETIME.value)
    elif str(dtype.base_type()) in ("String", "Utf8"):
        return str(FieldType.STRING.value)
    elif str(dtype.base_type()) == "Boolean":
        return str(FieldType.BOOLEAN.value)
    elif str(dtype.base_type()) == "Categorical":
        return str(FieldType.CATEGORICAL.value)
    else:
        return str(FieldType.UNKNOWN.value)


def _infer_schema(df: pl.DataFrame) -> Schema:
    """Infer DataForge Schema from a Polars DataFrame."""
    fields = []
    for col in df.columns:
        field_type = _infer_field_type(df[col].dtype)
        nullable = df[col].null_count() > 0
        fields.append(FieldSchema(name=col, field_type=field_type, nullable=nullable))
    return Schema(fields=fields)


def _compute_numeric_stats(series: pl.Series) -> dict[str, Any]:
    """Compute statistics for a numeric column."""
    stats: dict[str, Any] = {}
    try:
        stats["min"] = float(series.min())  # type: ignore[arg-type]
        stats["max"] = float(series.max())  # type: ignore[arg-type]
        stats["mean"] = float(series.mean())  # type: ignore[arg-type]
        stats["median"] = float(series.median())  # type: ignore[arg-type]
        stats["std"] = float(series.std())  # type: ignore[arg-type]
        stats["variance"] = float(series.var())  # type: ignore[arg-type]
        quantiles = series.quantile([0.25, 0.5, 0.75])
        stats["quantiles"] = {
            str(i): float(q)  # type: ignore[arg-type]
            for i, q in enumerate(quantiles)
        }
    except Exception as exc:
        logger.warning("Failed to compute numeric stats: %s", exc)
    return stats


def _compute_categorical_stats(series: pl.Series, row_count: int) -> dict[str, Any]:
    """Compute statistics for a categorical/string column."""
    stats: dict[str, Any] = {}
    try:
        value_counts = series.value_counts().sort("count", descending=True)
        stats["unique_count"] = int(series.n_unique())
        stats["unique_percentage"] = round(
            (stats["unique_count"] / row_count) * 100.0, 2
        ) if row_count > 0 else 0.0
        top_values = value_counts.head(10).to_dict()
        col_name = series.name
        stats["top_values"] = {
            str(k): int(v)
            for k, v in zip(top_values[col_name], top_values["count"], strict=False)
        }
        stats["top_values_percentage"] = {
            str(k): round((v / row_count) * 100.0, 2)
            for k, v in zip(top_values[col_name], top_values["count"], strict=False)
        }
    except Exception as exc:
        logger.warning("Failed to compute categorical stats: %s", exc)
    return stats


def _detect_issues(
    df: pl.DataFrame,
    schema: Schema,
    column_profiles: dict[str, ColumnProfile],
) -> list[Issue]:
    """Detect data quality issues from profiling results."""
    issues: list[Issue] = []
    row_count = df.height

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
                    description=(
                        f"Column '{field.name}' has only one unique value."
                    ),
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

    duplicate_rows = df.height - df.unique().height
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


class PolarsProfiler:
    """Polars-based profiling engine.

    Analyzes a Polars DataFrame and produces a Profile with statistics
    and detected issues.

    Example:
        profiler = PolarsProfiler.from_file("dataset.csv")
        result = profiler.profile()
        if result.success:
            print(result.value)
    """

    def __init__(self, df: pl.DataFrame, dataset: Dataset) -> None:
        self._df = df
        self._dataset = dataset

    @classmethod
    def from_file(cls, path: str, **options: Any) -> PolarsProfiler:
        """Create a profiler from a file path.

        Supports CSV and Parquet formats based on file extension.

        Args:
            path: Path to the data file.
            **options: Additional options passed to the Polars reader.
        """
        path_obj = Path(path)
        suffix = path_obj.suffix.lower()

        if suffix == ".csv":
            df = pl.read_csv(path, **options)
        elif suffix in (".parquet", ".pq"):
            df = pl.read_parquet(path, **options)
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

        schema = _infer_schema(df)
        dataset = Dataset(
            schema=schema,
            row_count=df.height,
            column_count=len(df.columns),
            metadata={"source_path": str(path_obj), "format": suffix.lstrip(".")},
        )
        return cls(df=df, dataset=dataset)

    @classmethod
    def from_dataframe(
        cls, df: pl.DataFrame, name: str = "dataframe"
    ) -> PolarsProfiler:
        """Create a profiler from an in-memory Polars DataFrame."""
        schema = _infer_schema(df)
        dataset = Dataset(
            schema=schema,
            row_count=df.height,
            column_count=len(df.columns),
            metadata={"source_name": name, "format": "dataframe"},
        )
        return cls(df=df, dataset=dataset)

    def profile(self) -> Result[Profile]:
        """Profile the dataset and return a Profile."""
        df = self._df
        dataset = self._dataset
        row_count = df.height

        column_profiles: dict[str, ColumnProfile] = {}

        for field in dataset.schema.fields:
            col = df[field.name]
            null_count = int(col.null_count())
            null_percentage = round(
                (null_count / row_count) * 100.0, 2
            ) if row_count > 0 else 0.0
            unique_count = int(col.n_unique())
            unique_percentage = round(
                (unique_count / row_count) * 100.0, 2
            ) if row_count > 0 else 0.0

            statistics: dict[str, Any] = {}

            if field.field_type in (FieldType.INTEGER.value, FieldType.FLOAT.value):
                statistics = _compute_numeric_stats(col)
            elif field.field_type in (
                FieldType.STRING.value,
                FieldType.CATEGORICAL.value,
            ):
                statistics = _compute_categorical_stats(col, row_count)

            column_profiles[field.name] = ColumnProfile(
                name=field.name,
                field_type=field.field_type,
                null_count=null_count,
                null_percentage=null_percentage,
                unique_count=unique_count,
                unique_percentage=unique_percentage,
                statistics=statistics,
            )

        issues = _detect_issues(df, dataset.schema, column_profiles)

        profile = Profile(
            dataset=dataset,
            columns=column_profiles,
            global_statistics={
                "row_count": row_count,
                "column_count": len(dataset.schema.fields),
                "duplicate_rows": df.height - df.unique().height,
            },
            issues=issues,
            metadata={"engine": "polars", "engine_version": pl.__version__},
        )

        return Result.ok(profile)
