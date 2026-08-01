__version__ = "0.1.0"

from dataforge.profiler.pandas import PandasProfiler
from dataforge.profiler.polars import PolarsProfiler

try:
    from dataforge.profiler.duckdb import DuckDBProfiler
    __all__ = ["DuckDBProfiler", "PandasProfiler", "PolarsProfiler"]
except ImportError:
    __all__ = ["PandasProfiler", "PolarsProfiler"]

