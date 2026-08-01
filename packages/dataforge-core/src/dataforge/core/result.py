"""Result wrapper — generic container for operation outcomes.

Result[T] forces explicit error handling and prevents silent exception
swallowing. Every public API that can fail should return a Result.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Generic, TypeVar

from dataforge.core.exceptions import DataForgeError
from dataforge.core.issue import Issue

T = TypeVar("T")


@dataclass(frozen=True)
class Result(Generic[T]):
    """Generic result wrapper for operations that can fail."""

    success: bool
    value: T | None = None
    error: DataForgeError | None = None
    issues: list[Issue] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def ok(
        cls,
        value: T,
        issues: list[Issue] | None = None,
        **metadata: Any,
    ) -> Result[T]:
        """Create a successful result."""
        return cls(
            success=True, value=value, issues=issues or [], metadata=dict(metadata)
        )

    @classmethod
    def fail(
        cls,
        error: DataForgeError,
        issues: list[Issue] | None = None,
        **metadata: Any,
    ) -> Result[T]:
        """Create a failed result."""
        return cls(
            success=False,
            error=error,
            issues=issues or [],
            metadata=dict(metadata),
        )
