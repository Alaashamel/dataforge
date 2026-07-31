from typing import Any, Dict, Optional

class DataForgeError(Exception):
    """Base exception for all DataForge errors."""
    code: str = "DF000"
    message: str = "An unexpected error occurred in DataForge."

    def __init__(
        self,
        message: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message or self.message)
        self.message = message or self.message
        self.details = details or {}

    def __str__(self) -> str:
        return f"[{self.code}] {self.message}" + (
            f" Details: {self.details}" if self.details else ""
        )


class ConfigurationError(DataForgeError):
    """Raised when configuration is invalid or missing."""
    code = "DF101"
    message = "Invalid or missing configuration."


class DataSourceError(DataForgeError):
    """Raised when a data source cannot be read or is invalid."""
    code = "DF201"
    message = "Data source error."


class SchemaError(DataForgeError):
    """Raised when a dataset schema check fails or schema is malformed."""
    code = "DF301"
    message = "Schema error."


class ValidationError(DataForgeError):
    """Raised when a dataset fails quality validation check execution."""
    code = "DF302"
    message = "Validation check execution error."


class ExecutionError(DataForgeError):
    """Raised when validation execution fails."""
    code = "DF401"
    message = "Execution failed."


class PluginError(DataForgeError):
    """Raised when plugin loading or hook execution fails."""
    code = "DF501"
    message = "Plugin error."
