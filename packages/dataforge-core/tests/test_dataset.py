import pytest
from dataforge.core.dataset import Dataset
from dataforge.core.schema import FieldSchema, FieldType, Schema


class TestDataset:
    def test_create_dataset(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        ds = Dataset(schema=schema, row_count=10, column_count=1)
        assert ds.row_count == 10
        assert ds.column_count == 1

    def test_dataset_defaults(self) -> None:
        schema = Schema(fields=[])
        ds = Dataset(schema=schema)
        assert ds.row_count == 0
        assert ds.column_count == 0
        assert ds.metadata == {}

    def test_negative_row_count_raises(self) -> None:
        schema = Schema(fields=[])
        with pytest.raises(ValueError, match="row_count"):
            Dataset(schema=schema, row_count=-1)

    def test_negative_column_count_raises(self) -> None:
        schema = Schema(fields=[])
        with pytest.raises(ValueError, match="column_count"):
            Dataset(schema=schema, column_count=-1)

    def test_dataset_with_metadata(self) -> None:
        schema = Schema(fields=[])
        ds = Dataset(schema=schema, metadata={"source": "test"})
        assert ds.metadata["source"] == "test"
