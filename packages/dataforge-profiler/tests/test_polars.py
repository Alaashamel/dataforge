from pathlib import Path

import pandas as pd
import polars as pl
import pytest
from dataforge.core.schema import FieldType
from dataforge.profiler import PandasProfiler, PolarsProfiler


class TestPolarsProfilerFromDataFrame:
    """Test creating and profiling from in-memory DataFrames."""

    def test_from_dataframe_creates_profiler(self) -> None:
        df = pl.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
        profiler = PolarsProfiler.from_dataframe(df, name="test")
        assert profiler is not None

    def test_from_dataframe_sets_row_count(self) -> None:
        df = pl.DataFrame({"a": [1, 2, 3]})
        profiler = PolarsProfiler.from_dataframe(df)
        assert profiler._dataset.row_count == 3

    def test_from_dataframe_sets_column_count(self) -> None:
        df = pl.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
        profiler = PolarsProfiler.from_dataframe(df)
        assert profiler._dataset.column_count == 2


class TestPolarsProfilerSchemaInference:
    """Test automatic schema inference from DataFrames."""

    def test_infer_integer_column(self) -> None:
        df = pl.DataFrame({"age": [25, 30, 35]})
        profiler = PolarsProfiler.from_dataframe(df)
        field = profiler._dataset.schema.get_field("age")
        assert field is not None
        assert field.field_type == FieldType.INTEGER.value

    def test_infer_float_column(self) -> None:
        df = pl.DataFrame({"salary": [50000.0, 60000.0, 70000.0]})
        profiler = PolarsProfiler.from_dataframe(df)
        field = profiler._dataset.schema.get_field("salary")
        assert field is not None
        assert field.field_type == FieldType.FLOAT.value

    def test_infer_string_column(self) -> None:
        df = pl.DataFrame({"name": ["Alice", "Bob", "Charlie"]})
        profiler = PolarsProfiler.from_dataframe(df)
        field = profiler._dataset.schema.get_field("name")
        assert field is not None
        assert field.field_type == FieldType.STRING.value

    def test_infer_nullable_column(self) -> None:
        df = pl.DataFrame({"email": ["a@test.com", None, "c@test.com"]})
        profiler = PolarsProfiler.from_dataframe(df)
        field = profiler._dataset.schema.get_field("email")
        assert field is not None
        assert field.nullable is True

    def test_infer_non_nullable_column(self) -> None:
        df = pl.DataFrame({"id": [1, 2, 3]})
        profiler = PolarsProfiler.from_dataframe(df)
        field = profiler._dataset.schema.get_field("id")
        assert field is not None
        assert field.nullable is False


class TestPolarsProfilerStatistics:
    """Test statistical computation."""

    def test_numeric_statistics(self) -> None:
        df = pl.DataFrame({"age": [25, 30, 35, 40, 45]})
        profiler = PolarsProfiler.from_dataframe(df)
        result = profiler.profile()
        assert result.success is True
        profile = result.value
        assert profile is not None
        col_profile = profile.columns["age"]
        assert col_profile.statistics["min"] == 25.0
        assert col_profile.statistics["max"] == 45.0
        assert col_profile.statistics["mean"] == 35.0

    def test_null_count(self) -> None:
        df = pl.DataFrame({"a": [1, None, 3, None, 5]})
        profiler = PolarsProfiler.from_dataframe(df)
        result = profiler.profile()
        assert result.success is True
        col_profile = result.value.columns["a"]
        assert col_profile.null_count == 2
        assert col_profile.null_percentage == 40.0

    def test_unique_count(self) -> None:
        df = pl.DataFrame({"a": [1, 2, 2, 3, 3, 3]})
        profiler = PolarsProfiler.from_dataframe(df)
        result = profiler.profile()
        assert result.success is True
        col_profile = result.value.columns["a"]
        assert col_profile.unique_count == 3

    def test_categorical_frequencies(self) -> None:
        df = pl.DataFrame({"color": ["red", "blue", "red", "green", "red"]})
        profiler = PolarsProfiler.from_dataframe(df)
        result = profiler.profile()
        assert result.success is True
        col_profile = result.value.columns["color"]
        assert "top_values" in col_profile.statistics
        assert col_profile.statistics["top_values"]["red"] == 3

    def test_global_statistics(self) -> None:
        df = pl.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
        profiler = PolarsProfiler.from_dataframe(df)
        result = profiler.profile()
        assert result.success is True
        assert result.value.global_statistics["row_count"] == 3
        assert result.value.global_statistics["column_count"] == 2


class TestPolarsProfilerIssues:
    """Test automatic issue detection."""

    def test_high_nulls_detected(self) -> None:
        df = pl.DataFrame({"a": [1, None, None, None, None]})
        profiler = PolarsProfiler.from_dataframe(df)
        result = profiler.profile()
        assert result.success is True
        issues = result.value.issues
        null_issues = [i for i in issues if i.code == "PROF-NULL-001"]
        assert len(null_issues) == 1
        assert null_issues[0].severity == "high"

    def test_constant_column_detected(self) -> None:
        df = pl.DataFrame({"a": [1, 1, 1, 1, 1]})
        profiler = PolarsProfiler.from_dataframe(df)
        result = profiler.profile()
        assert result.success is True
        issues = result.value.issues
        const_issues = [i for i in issues if i.code == "PROF-CONST-001"]
        assert len(const_issues) == 1
        assert const_issues[0].severity == "medium"

    def test_duplicate_rows_detected(self) -> None:
        df = pl.DataFrame({"a": [1, 2, 3, 1, 2]})
        profiler = PolarsProfiler.from_dataframe(df)
        result = profiler.profile()
        assert result.success is True
        issues = result.value.issues
        dup_issues = [i for i in issues if i.code == "PROF-DUP-001"]
        assert len(dup_issues) == 1
        assert dup_issues[0].affected_rows == 2

    def test_no_issues_on_clean_data(self) -> None:
        df = pl.DataFrame(
            {"a": [1, 2, 3, 4, 5], "b": ["x", "y", "z", "w", "v"]}
        )
        profiler = PolarsProfiler.from_dataframe(df)
        result = profiler.profile()
        assert result.success is True
        assert result.value.issue_count == 0


class TestPolarsProfilerFromFile:
    """Test loading from files."""

    def test_from_csv(self, tmp_path: Path) -> None:
        csv_path = tmp_path / "test.csv"
        csv_path.write_text("a,b\n1,x\n2,y\n3,z\n")
        profiler = PolarsProfiler.from_file(str(csv_path))
        assert profiler._dataset.row_count == 3
        assert profiler._dataset.column_count == 2

    def test_from_parquet(self, tmp_path: Path) -> None:
        pq_path = tmp_path / "test.parquet"
        df = pl.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
        df.write_parquet(pq_path)
        profiler = PolarsProfiler.from_file(str(pq_path))
        assert profiler._dataset.row_count == 3
        assert profiler._dataset.column_count == 2

    def test_from_file_unsupported_format(self, tmp_path: Path) -> None:
        txt_path = tmp_path / "test.txt"
        txt_path.write_text("hello")
        with pytest.raises(ValueError, match="Unsupported file format"):
            PolarsProfiler.from_file(str(txt_path))


class TestPolarsProfilerEmptyData:
    """Test edge cases with empty DataFrames."""

    def test_empty_dataframe(self) -> None:
        df = pl.DataFrame({"a": pl.Series([], dtype=pl.Int64)})
        profiler = PolarsProfiler.from_dataframe(df)
        result = profiler.profile()
        assert result.success is True
        assert result.value.dataset.row_count == 0
        assert result.value.global_statistics["row_count"] == 0


class TestPolarsVsPandasConsistency:
    """Test that Polars and Pandas adapters produce consistent results."""

    def test_same_statistics_both_engines(self) -> None:
        data = {"a": [1, 2, 3, 4, 5], "b": ["x", "y", "z", "w", "v"]}
        pdf = PandasProfiler.from_dataframe(pd.DataFrame(data))
        ldf = PolarsProfiler.from_dataframe(pl.DataFrame(data))

        p_result = pdf.profile()
        l_result = ldf.profile()

        assert p_result.success is True
        assert l_result.success is True

        p_profile = p_result.value
        l_profile = l_result.value

        assert p_profile.dataset.row_count == l_profile.dataset.row_count
        assert p_profile.dataset.column_count == l_profile.dataset.column_count
        assert p_profile.issue_count == l_profile.issue_count
