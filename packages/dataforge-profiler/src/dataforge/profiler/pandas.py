"""Pandas profiling adapter — analyzes Pandas DataFrames.

This adapter implements the ProfilerEngine protocol using Pandas
as the computation engine. It supports CSV, Parquet, and in-memory
DataFrames.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pandas as pd
from dataforge.core.dataset import Dataset
from dataforge.core.issue import Issue
from dataforge.core.profile import ColumnProfile, Profile
from dataforge.core.result import Result
from dataforge.core.schema import FieldSchema, FieldType, Schema
from dataforge.core.severity import Severity

logger = logging.getLogger(__name__)


def _infer_field_type(dtype: Any) -> str:
    """Infer DataForge FieldType from a pandas dtype."""
    if pd.api.types.is_integer_dtype(dtype):
        return str(FieldType.INTEGER.value)
    elif pd.api.types.is_float_dtype(dtype):
        return str(FieldType.FLOAT.value)
    elif pd.api.types.is_bool_dtype(dtype):
        return str(FieldType.BOOLEAN.value)
    elif pd.api.types.is_datetime64_any_dtype(dtype):
        return str(FieldType.DATETIME.value)
    elif pd.api.types.is_object_dtype(dtype) or pd.api.types.is_string_dtype(dtype):
        return str(FieldType.STRING.value)
    elif pd.api.types.is_categorical_dtype(dtype):
        return str(FieldType.CATEGORICAL.value)
    else:
        return str(FieldType.UNKNOWN.value)


def _infer_schema(df: pd.DataFrame) -> Schema:
    """Infer DataForge Schema from a Pandas DataFrame."""
    fields = []
    for col in df.columns:
        field_type = _infer_field_type(df[col].dtype)
        nullable = bool(df[col].isna().any())
        fields.append(FieldSchema(name=col, field_type=field_type, nullable=nullable))
    return Schema(fields=fields)


def _compute_numeric_stats(series: pd.Series) -> dict[str, Any]:
    """Compute statistics for a numeric column."""
    stats: dict[str, Any] = {}
    try:
        stats["min"] = float(series.min())
        stats["max"] = float(series.max())
        stats["mean"] = float(series.mean())
        stats["median"] = float(series.median())
        stats["std"] = float(series.std())
        stats["variance"] = float(series.var())
        quantiles = series.quantile([0.25, 0.5, 0.75]).to_dict()
        stats["quantiles"] = {str(k): float(v) for k, v in quantiles.items()}
    except Exception as exc:
        logger.warning("Failed to compute numeric stats: %s", exc)
    return stats


def _compute_categorical_stats(series: pd.Series, row_count: int) -> dict[str, Any]:
    """Compute statistics for a categorical/string column."""
    stats: dict[str, Any] = {}
    try:
        value_counts = series.value_counts(dropna=False)
        stats["unique_count"] = int(series.nunique(dropna=True))
        stats["unique_percentage"] = round(
            (stats["unique_count"] / row_count) * 100.0, 2
        ) if row_count > 0 else 0.0
        top_values = value_counts.head(10).to_dict()
        stats["top_values"] = {str(k): int(v) for k, v in top_values.items()}
        stats["top_values_percentage"] = {
            str(k): round((v / row_count) * 100.0, 2)
            for k, v in top_values.items()
        }
    except Exception as exc:
        logger.warning("Failed to compute categorical stats: %s", exc)
    return stats


def _detect_issues(
    df: pd.DataFrame,
    schema: Schema,
    column_profiles: dict[str, ColumnProfile],
) -> list[Issue]:
    """Detect data quality issues from profiling results."""
    issues: list[Issue] = []
    row_count = len(df)

    for field in schema.fields:
        profile = column_profiles.get(field.name)
        if profile is None:
            continue

        col = df[field.name]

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
                    evidence={"unique_count": 1, "value": str(col.iloc[0])},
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

    duplicate_rows = df.duplicated().sum()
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


class PandasProfiler:
    """Pandas-based profiling engine.

    Analyzes a Pandas DataFrame and produces a Profile with statistics
    and detected issues.

    Example:
        profiler = PandasProfiler.from_file("dataset.csv")
        result = profiler.profile()
        if result.success:
            print(result.value)
    """

    def __init__(self, df: pd.DataFrame, dataset: Dataset) -> None:
        self._df = df
        self._dataset = dataset

    @classmethod
    def from_file(cls, path: str, **options: Any) -> PandasProfiler:
        """Create a profiler from a file path.

        Supports CSV and Parquet formats based on file extension.

        Args:
            path: Path to the data file.
            **options: Additional options passed to the pandas reader.
        """
        path_obj = Path(path)
        suffix = path_obj.suffix.lower()

        if suffix == ".csv":
            df = pd.read_csv(path, **options)
        elif suffix in (".parquet", ".pq"):
            df = pd.read_parquet(path, **options)
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

        schema = _infer_schema(df)
        dataset = Dataset(
            schema=schema,
            row_count=len(df),
            column_count=len(df.columns),
            metadata={"source_path": str(path_obj), "format": suffix.lstrip(".")},
        )
        return cls(df=df, dataset=dataset)

    @classmethod
    def from_dataframe(
        cls, df: pd.DataFrame, name: str = "dataframe"
    ) -> PandasProfiler:
        """Create a profiler from an in-memory Pandas DataFrame."""
        schema = _infer_schema(df)
        dataset = Dataset(
            schema=schema,
            row_count=len(df),
            column_count=len(df.columns),
            metadata={"source_name": name, "format": "dataframe"},
        )
        return cls(df=df, dataset=dataset)

    def profile(self) -> Result[Profile]:
        """Profile the dataset and return a Profile."""
        df = self._df
        dataset = self._dataset
        row_count = len(df)

        column_profiles: dict[str, ColumnProfile] = {}

        for field in dataset.schema.fields:
            col = df[field.name]
            null_count = int(col.isna().sum())
            null_percentage = round(
                (null_count / row_count) * 100.0, 2
            ) if row_count > 0 else 0.0
            unique_count = int(col.nunique(dropna=True))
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
                "duplicate_rows": int(df.duplicated().sum()),
                "memory_bytes": int(df.memory_usage(deep=True).sum()),
            },
            issues=issues,
            metadata={"engine": "pandas", "engine_version": pd.__version__},
        )

        return Result.ok(profile)
