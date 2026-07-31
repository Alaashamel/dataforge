"""Severity levels for issues, validation results, and diagnostics."""

from enum import Enum


class Severity(Enum):
    """Represents the severity of a validation failure, anomaly, or diagnostic finding.

    Severity levels allow users and systems to triage findings by importance,
    enabling workflows like "fail on CRITICAL, warn on MEDIUM, ignore LOW."
    """

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

    def __str__(self) -> str:
        return self.value

    @property
    def numeric(self) -> int:
        """Returns a numeric weight for ordering and comparison.

        Higher values indicate more severe findings. Useful for threshold-based
        filtering (e.g., "only show issues with severity >= HIGH").
        """
        weights = {
            Severity.CRITICAL: 5,
            Severity.HIGH: 4,
            Severity.MEDIUM: 3,
            Severity.LOW: 2,
            Severity.INFO: 1,
        }
        return weights[self]

    def __ge__(self, other: object) -> bool:
        if not isinstance(other, Severity):
            return NotImplemented
        return self.numeric >= other.numeric

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, Severity):
            return NotImplemented
        return self.numeric > other.numeric

    def __le__(self, other: object) -> bool:
        if not isinstance(other, Severity):
            return NotImplemented
        return self.numeric <= other.numeric

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Severity):
            return NotImplemented
        return self.numeric < other.numeric
