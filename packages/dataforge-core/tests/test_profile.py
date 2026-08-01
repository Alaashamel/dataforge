
from dataforge.core.dataset import Dataset
from dataforge.core.profile import ColumnProfile, Profile
from dataforge.core.schema import FieldSchema, FieldType, Schema


class TestColumnProfile:
    def test_create_column_profile(self) -> None:
        profile = ColumnProfile(
            name="age",
            field_type=FieldType.INTEGER.value,
            null_count=10,
            null_percentage=1.0,
            unique_count=50,
            unique_percentage=5.0,
        )
        assert profile.name == "age"
        assert profile.null_count == 10
        assert profile.unique_count == 50

    def test_column_profile_with_statistics(self) -> None:
        profile = ColumnProfile(
            name="salary",
            field_type=FieldType.FLOAT.value,
            statistics={"min": 30000.0, "max": 150000.0, "mean": 75000.0},
        )
        assert profile.statistics["min"] == 30000.0
        assert profile.statistics["max"] == 150000.0


class TestProfile:
    def test_create_profile(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema, row_count=100, column_count=1)
        profile = Profile(dataset=dataset)
        assert profile.dataset == dataset
        assert profile.column_count == 0

    def test_profile_with_columns(self) -> None:
        schema = Schema(
            fields=[
                FieldSchema(name="id", field_type=FieldType.INTEGER),
                FieldSchema(name="name", field_type=FieldType.STRING),
            ]
        )
        dataset = Dataset(schema=schema, row_count=100, column_count=2)
        profile = Profile(
            dataset=dataset,
            columns={
                "id": ColumnProfile(name="id", field_type=FieldType.INTEGER.value),
                "name": ColumnProfile(name="name", field_type=FieldType.STRING.value),
            },
        )
        assert profile.column_count == 2
        assert "id" in profile.column_names
        assert "name" in profile.column_names

    def test_profile_issue_count(self) -> None:
        from dataforge.core.issue import Issue
        from dataforge.core.severity import Severity

        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema)
        issues = [
            Issue(
                code="PROF-001",
                severity=Severity.LOW.value,
                title="test",
                description="test",
            )
        ]
        profile = Profile(dataset=dataset, issues=issues)
        assert profile.issue_count == 1

    def test_profile_column_names_ordered(self) -> None:
        schema = Schema(
            fields=[
                FieldSchema(name="a", field_type=FieldType.STRING),
                FieldSchema(name="b", field_type=FieldType.INTEGER),
                FieldSchema(name="c", field_type=FieldType.FLOAT),
            ]
        )
        dataset = Dataset(schema=schema)
        profile = Profile(
            dataset=dataset,
            columns={
                "a": ColumnProfile(name="a", field_type=FieldType.STRING.value),
                "b": ColumnProfile(name="b", field_type=FieldType.INTEGER.value),
                "c": ColumnProfile(name="c", field_type=FieldType.FLOAT.value),
            },
        )
        assert profile.column_names == ["a", "b", "c"]
