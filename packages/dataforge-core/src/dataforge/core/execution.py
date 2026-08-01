"""Execution context — tracks runtime metadata for observability.

Every analysis run should be wrapped in an ExecutionContext to enable
tracing, logging, and auditability.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from dataforge.core.logging import configure_logging, get_logger

logger = get_logger(__name__)


@dataclass
class ExecutionContext:
    """Tracks execution metadata for a single analysis run.

    Attributes:
        execution_id: Unique identifier for this execution.
        trace_id: Optional trace identifier for distributed tracing.
        started_at: UTC timestamp when execution started.
        metadata: Arbitrary key-value metadata.
    """

    execution_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    trace_id: str | None = None
    started_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str, Any] = field(default_factory=dict)

    def __enter__(self) -> ExecutionContext:
        configure_logging()
        logger.info("Execution started", extra={"execution_id": self.execution_id})
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if exc_type is None:
            logger.info(
                "Execution completed",
                extra={"execution_id": self.execution_id},
            )
        else:
            logger.error(
                "Execution failed",
                exc_info=(exc_type, exc_val, exc_tb),
                extra={"execution_id": self.execution_id},
            )

    def log(self, message: str, **kwargs: Any) -> None:
        """Log a message within this execution context."""
        logger.info(message, extra={"execution_id": self.execution_id, **kwargs})

    def error(self, message: str, **kwargs: Any) -> None:
        """Log an error within this execution context."""
        logger.error(message, extra={"execution_id": self.execution_id, **kwargs})
