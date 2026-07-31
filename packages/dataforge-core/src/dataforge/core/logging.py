import contextvars
import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any, Dict, Optional

# Context variables for tracing metadata
trace_id_ctx = contextvars.ContextVar("trace_id", default=None)
execution_id_ctx = contextvars.ContextVar("execution_id", default=None)


class JSONFormatter(logging.Formatter):
    """Custom formatter to output structured logs as JSON lines."""

    def format(self, record: logging.LogRecord) -> str:
        log_data: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
        }

        # Inject tracing metadata from ContextVars if available
        trace_id = trace_id_ctx.get()
        if trace_id:
            log_data["trace_id"] = trace_id

        execution_id = execution_id_ctx.get()
        if execution_id:
            log_data["execution_id"] = execution_id

        # Inject any extra dictionary arguments passed in standard logging (e.g. extra={})
        if hasattr(record, "extra") and isinstance(record.extra, dict):  # type: ignore
            log_data.update(record.extra)  # type: ignore

        # If exception information is present, format and include it
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data)


def configure_logging(level: str = "INFO", log_format: str = "JSON") -> None:
    """Configures the root logger with the specified level and format."""
    root_logger = logging.getLogger()
    
    # Clear existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # Set log level
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    root_logger.setLevel(numeric_level)

    # Create handler
    handler = logging.StreamHandler(sys.stdout)

    # Apply formatter
    if log_format.upper() == "JSON":
        formatter = JSONFormatter()
    else:
        formatter = logging.Formatter(
            "[%(asctime)s] %(levelname)s in %(name)s: %(message)s"
        )

    handler.setFormatter(formatter)
    root_logger.addHandler(handler)


def get_logger(name: str) -> logging.Logger:
    """Fetches a logger instance with tracing metadata capabilities."""
    return logging.getLogger(name)
