"""Issue model — represents a single finding from any analysis.

An Issue is the universal language of data quality. Whether it comes
from the profiler, validator, drift analyzer, or ML health checker,
it is always represented as an Issue with a code, severity, and evidence.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Issue:
    """A single finding from any analysis.

    Attributes:
        code: Machine-readable issue code (e.g., "PROF-NULL-001").
        severity: Severity level of the issue.
        title: Short human-readable title.
        description: Detailed explanation of the issue.
        evidence: Numeric values, sample rows, or other diagnostic data.
        recommendation: Suggested remediation, if any.
        affected_columns: Columns involved in this issue.
        affected_rows: Number of rows affected, if applicable.
    """

    code: str
    severity: str  # Severity enum value
    title: str
    description: str
    evidence: dict[str, Any] = field(default_factory=dict)
    recommendation: str | None = None
    affected_columns: list[str] = field(default_factory=list)
    affected_rows: int | None = None

    def __post_init__(self) -> None:
        if not self.code:
            raise ValueError("Issue code must not be empty.")
        if not self.title:
            raise ValueError("Issue title must not be empty.")
        if not self.description:
            raise ValueError("Issue description must not be empty.")
