"""Profiler engine interface — defines the contract for all profiling adapters.

A ProfilerEngine is responsible for analyzing a Dataset and producing
a Profile. Each computation engine (Pandas, Polars, DuckDB, PyArrow)
provides its own implementation.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from dataforge.core.dataset import Dataset
from dataforge.core.profile import Profile
from dataforge.core.result import Result


@runtime_checkable
class ProfilerEngine(Protocol):
    """Protocol defining the profiling engine interface.

    All profiling adapters must implement this protocol.
    """

    def profile(self, dataset: Dataset) -> Result[Profile]:
        """Profile a dataset and return statistical results.

        Args:
            dataset: The dataset to profile.

        Returns:
            Result containing the Profile on success, or an error on failure.
        """
