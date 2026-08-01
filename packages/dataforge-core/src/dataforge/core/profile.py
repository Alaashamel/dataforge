"""Profile models — results of dataset profiling.

A Profile contains per-column statistics and global dataset statistics.
It is produced by the profiler and consumed by reports, validators,
and quality engines.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from dataforge.core.dataset import Dataset
from dataforge.core.issue import Issue


@dataclass
class ColumnProfile:
    """Profiling results for a single column.

    Attributes:
        name: Column name.
        field_type: Inferred or declared field type.
        null_count: Number of null values.
        null_percentage: Percentage of null values (0.0 to 100.0).
        unique_count: Number of unique values.
        unique_percentage: Percentage of unique values.
        statistics: Engine-specific statistics (numeric, categorical, datetime).
    """

    name: str
    field_type: str
    null_count: int = 0
    null_percentage: float = 0.0
    unique_count: int = 0
    unique_percentage: float = 0.0
    statistics: dict[str, Any] = field(default_factory=dict)


@dataclass
class Profile:
    """Complete profiling results for a dataset.

    Attributes:
        dataset: The dataset that was profiled.
        columns: Per-column profiling results.
        global_statistics: Dataset-wide statistics.
        issues: Issues found during profiling.
        metadata: Profiling metadata (engine, duration, version).
    """

    dataset: Dataset
    columns: dict[str, ColumnProfile] = field(default_factory=dict)
    global_statistics: dict[str, Any] = field(default_factory=dict)
    issues: list[Issue] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def column_names(self) -> list[str]:
        """Returns the ordered list of profiled column names."""
        return list(self.columns.keys())

    @property
    def column_count(self) -> int:
        """Returns the number of profiled columns."""
        return len(self.columns)

    @property
    def issue_count(self) -> int:
        """Returns the number of issues found."""
        return len(self.issues)
