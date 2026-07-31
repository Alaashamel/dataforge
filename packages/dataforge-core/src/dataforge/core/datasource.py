"""DataSource abstraction — represents where data comes from.

A DataSource is a lightweight descriptor. It does NOT hold the data itself;
it describes how to locate and read the data. Execution engines (adapters)
use DataSource metadata to actually load rows.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, Optional


class SourceType(Enum):
    """Enumerates the supported categories of data sources."""

    FILE = "file"
    DATABASE = "database"
    DATAFRAME = "dataframe"
    URL = "url"


@dataclass(frozen=True)
class DataSource:
    """Immutable descriptor for a data source.

    Attributes:
        source_type: Category of the data source.
        uri: Location identifier (file path, connection string, URL).
        format: Optional format hint (csv, parquet, json, etc.).
        options: Adapter-specific options (e.g., delimiter, encoding, sheet name).
        name: Human-readable label for the data source.
    """

    source_type: SourceType
    uri: str
    format: Optional[str] = None
    options: Dict[str, Any] = field(default_factory=dict)
    name: Optional[str] = None

    def __post_init__(self) -> None:
        if not self.uri:
            raise ValueError("DataSource uri must not be empty.")

    @classmethod
    def from_file(
        cls,
        path: str,
        format: Optional[str] = None,
        name: Optional[str] = None,
        **options: Any,
    ) -> "DataSource":
        """Create a DataSource from a local file path.

        Args:
            path: Filesystem path to the data file.
            format: Optional format override (e.g., "csv", "parquet").
                    If omitted, the format is inferred from the file extension.
            name: Optional human-readable label.
            **options: Adapter-specific options forwarded to the reader.
        """
        inferred_format = format
        if inferred_format is None and "." in path:
            inferred_format = path.rsplit(".", 1)[-1].lower()

        return cls(
            source_type=SourceType.FILE,
            uri=path,
            format=inferred_format,
            options=dict(options),
            name=name or path,
        )

    @classmethod
    def from_database(
        cls,
        connection_string: str,
        table: Optional[str] = None,
        query: Optional[str] = None,
        name: Optional[str] = None,
        **options: Any,
    ) -> "DataSource":
        """Create a DataSource from a database connection.

        Args:
            connection_string: Database connection URI.
            table: Table name to read from.
            query: SQL query to execute.
            name: Optional human-readable label.
            **options: Additional options (e.g., schema, limit).
        """
        opts: Dict[str, Any] = dict(options)
        if table:
            opts["table"] = table
        if query:
            opts["query"] = query

        return cls(
            source_type=SourceType.DATABASE,
            uri=connection_string,
            format="sql",
            options=opts,
            name=name or connection_string,
        )

    @classmethod
    def from_dataframe(
        cls,
        dataframe: Any,
        name: Optional[str] = None,
    ) -> "DataSource":
        """Create a DataSource wrapping an in-memory dataframe object.

        The actual dataframe is stored in the options dict under the key
        '_dataframe'. This allows the DataSource descriptor to remain
        serializable for everything except the dataframe reference itself.

        Args:
            dataframe: A Pandas DataFrame, Polars DataFrame, or similar.
            name: Optional human-readable label.
        """
        return cls(
            source_type=SourceType.DATAFRAME,
            uri="memory://dataframe",
            format="dataframe",
            options={"_dataframe": dataframe},
            name=name or "in-memory dataframe",
        )
