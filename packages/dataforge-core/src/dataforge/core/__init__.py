"""DataForge Core — foundational abstractions for the DataForge ecosystem.

This package provides the domain models, execution context, configuration,
logging, and exception hierarchy used by all other DataForge packages.

Import only what you need. The core has zero heavy dependencies.
"""

from dataforge.core.config import DEFAULT_CONFIG, ConfigManager, settings
from dataforge.core.dataset import Dataset
from dataforge.core.datasource import DataSource, SourceType
from dataforge.core.exceptions import (
    ConfigurationError,
    DataForgeError,
    DataSourceError,
    ExecutionError,
    PluginError,
    SchemaError,
    ValidationError,
)
from dataforge.core.execution import ExecutionContext
from dataforge.core.issue import Issue
from dataforge.core.logging import configure_logging, get_logger
from dataforge.core.profile import ColumnProfile, Profile
from dataforge.core.reporting import (
    BaseReport,
    DriftReport,
    MLHealthReport,
    ReportMetadata,
    ValidationReport,
)
from dataforge.core.result import Result
from dataforge.core.schema import FieldSchema, FieldType, Schema
from dataforge.core.serialization import to_dict, to_json
from dataforge.core.severity import Severity

__version__ = "0.1.0"

__all__ = [
    "DEFAULT_CONFIG",
    "BaseReport",
    "ColumnProfile",
    "ConfigManager",
    "ConfigurationError",
    "DataForgeError",
    "DataSource",
    "DataSourceError",
    "Dataset",
    "DriftReport",
    "ExecutionContext",
    "ExecutionError",
    "FieldSchema",
    "FieldType",
    "Issue",
    "MLHealthReport",
    "PluginError",
    "Profile",
    "ReportMetadata",
    "Result",
    "Schema",
    "SchemaError",
    "Severity",
    "SourceType",
    "ValidationError",
    "ValidationReport",
    "__version__",
    "configure_logging",
    "get_logger",
    "settings",
    "to_dict",
    "to_json",
]
