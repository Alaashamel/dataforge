"""Dataset abstraction — represents a loaded dataset with its schema.

A Dataset is the primary unit of analysis. It couples a Schema with
engine-specific data access. Adapters produce Datasets; profilers,
validators, and drift analyzers consume them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from dataforge.core.schema import Schema

if TYPE_CHECKING:
    pass


@dataclass(frozen=True)
class Dataset:
    """Immutable descriptor for a loaded dataset.

    Attributes:
        schema: The dataset schema.
        row_count: Number of rows in the dataset.
        column_count: Number of columns in the dataset.
        metadata: Arbitrary metadata about the dataset.
    """

    schema: Schema
    row_count: int = 0
    column_count: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.row_count < 0:
            raise ValueError("Dataset row_count must not be negative.")
        if self.column_count < 0:
            raise ValueError("Dataset column_count must not be negative.")
