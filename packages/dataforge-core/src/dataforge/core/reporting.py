"""Base report models — shared across all reporting outputs.

Reports are structured containers for analysis results. They are
rendered by `dataforge-reports` into HTML, Markdown, or JSON.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from dataforge.core.dataset import Dataset
from dataforge.core.issue import Issue


@dataclass(frozen=True)
class ReportMetadata:
    """Metadata about a report execution.

    Attributes:
        report_type: Type of report (profile, validation, drift, ml_health, quality).
        engine_version: DataForge version used to generate the report.
        generated_at: ISO timestamp of report generation.
        execution_time_ms: Time taken to generate the report in milliseconds.
        config: Configuration used for the analysis.
    """

    report_type: str
    engine_version: str = "0.1.0"
    generated_at: str = ""
    execution_time_ms: float = 0.0
    config: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class BaseReport:
    """Base class for all DataForge reports."""

    dataset: Dataset
    metadata: ReportMetadata
    issues: list[Issue] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ValidationReport(BaseReport):
    """Report produced by a validation run.

    Attributes:
        suite_name: Name of the validation suite.
        passed: Whether all checks passed.
        checks_passed: Number of checks that passed.
        checks_failed: Number of checks that failed.
        rule_results: Per-rule breakdown.
    """

    suite_name: str = ""
    passed: bool = False
    checks_passed: int = 0
    checks_failed: int = 0
    rule_results: list[dict[str, Any]] = field(default_factory=list)


@dataclass(frozen=True)
class DriftReport(BaseReport):
    """Report produced by a drift analysis run.

    Attributes:
        reference_dataset: The reference dataset.
        current_dataset: The current dataset.
        overall_drift_score: Aggregate drift score.
        column_drifts: Per-column drift metrics.
        schema_drift: Schema change summary, if any.
    """

    reference_dataset: Dataset | None = None
    current_dataset: Dataset | None = None
    overall_drift_score: float = 0.0
    column_drifts: list[dict[str, Any]] = field(default_factory=list)
    schema_drift: dict[str, Any] | None = None


@dataclass(frozen=True)
class MLHealthReport(BaseReport):
    """Report produced by an ML dataset health analysis.

    Attributes:
        target_column: The target column name, if supervised.
        health_score: Overall health score.
        dimensions: Per-dimension scores.
        findings: Detailed findings.
    """

    target_column: str | None = None
    health_score: float = 0.0
    dimensions: dict[str, float] = field(default_factory=dict)
    findings: list[dict[str, Any]] = field(default_factory=list)
