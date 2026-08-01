from pathlib import Path

import pandas as pd
import pytest

pytest.importorskip("duckdb")

from dataforge.profiler import DuckDBProfiler


class TestDuckDBProfilerFromFile:
    """Test DuckDB profiler file loading."""

    def test_from_csv(self, tmp_path: Path) -> None:
        csv_path = tmp_path / "test.csv"
        csv_path.write_text("a,b\n1,x\n2,y\n3,z\n")
        profiler = DuckDBProfiler.from_file(str(csv_path))
        assert profiler._dataset.row_count == 3
        assert profiler._dataset.column_count == 2
        profiler.close()

    def test_from_parquet(self, tmp_path: Path) -> None:
        pq_path = tmp_path / "test.parquet"
        df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
        df.to_parquet(pq_path, index=False)
        profiler = DuckDBProfiler.from_file(str(pq_path))
        assert profiler._dataset.row_count == 3
        assert profiler._dataset.column_count == 2
        profiler.close()

    def test_from_file_unsupported_format(self, tmp_path: Path) -> None:
        txt_path = tmp_path / "test.txt"
        txt_path.write_text("hello")
        with pytest.raises(ValueError, match="Unsupported file format"):
            DuckDBProfiler.from_file(str(txt_path))


class TestDuckDBProfilerStatistics:
    """Test DuckDB profiler statistics."""

    def test_numeric_statistics(self, tmp_path: Path) -> None:
        csv_path = tmp_path / "test.csv"
        csv_path.write_text("age\n25\n30\n35\n40\n45\n")
        profiler = DuckDBProfiler.from_file(str(csv_path))
        result = profiler.profile()
        assert result.success is True
        col_profile = result.value.columns["age"]
        assert col_profile.statistics["min"] == 25.0
        assert col_profile.statistics["max"] == 45.0
        assert col_profile.statistics["mean"] == 35.0
        profiler.close()

    def test_null_count(self, tmp_path: Path) -> None:
        csv_path = tmp_path / "test.csv"
        csv_path.write_text("a\n1\n\n3\n\n5\n")
        profiler = DuckDBProfiler.from_file(str(csv_path))
        result = profiler.profile()
        assert result.success is True
        col_profile = result.value.columns["a"]
        assert col_profile.null_count == 2
        assert col_profile.null_percentage == 40.0
        profiler.close()

    def test_categorical_frequencies(self, tmp_path: Path) -> None:
        csv_path = tmp_path / "test.csv"
        csv_path.write_text("color\nred\nblue\nred\ngreen\nred\n")
        profiler = DuckDBProfiler.from_file(str(csv_path))
        result = profiler.profile()
        assert result.success is True
        col_profile = result.value.columns["color"]
        assert "top_values" in col_profile.statistics
        assert col_profile.statistics["top_values"]["red"] == 3
        profiler.close()


class TestDuckDBProfilerIssues:
    """Test DuckDB profiler issue detection."""

    def test_high_nulls_detected(self, tmp_path: Path) -> None:
        csv_path = tmp_path / "test.csv"
        csv_path.write_text("a\n1\n\n\n\n\n")
        profiler = DuckDBProfiler.from_file(str(csv_path))
        result = profiler.profile()
        assert result.success is True
        issues = result.value.issues
        null_issues = [i for i in issues if i.code == "PROF-NULL-001"]
        assert len(null_issues) == 1
        assert null_issues[0].severity == "high"
        profiler.close()

    def test_constant_column_detected(self, tmp_path: Path) -> None:
        csv_path = tmp_path / "test.csv"
        csv_path.write_text("a\n1\n1\n1\n1\n1\n")
        profiler = DuckDBProfiler.from_file(str(csv_path))
        result = profiler.profile()
        assert result.success is True
        issues = result.value.issues
        const_issues = [i for i in issues if i.code == "PROF-CONST-001"]
        assert len(const_issues) == 1
        assert const_issues[0].severity == "medium"
        profiler.close()
