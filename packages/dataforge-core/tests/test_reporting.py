
from dataforge.core.dataset import Dataset
from dataforge.core.reporting import BaseReport, ReportMetadata
from dataforge.core.schema import FieldSchema, FieldType, Schema


class TestReportMetadata:
    def test_create_metadata(self) -> None:
        metadata = ReportMetadata(report_type="profile")
        assert metadata.report_type == "profile"
        assert metadata.engine_version == "0.1.0"

    def test_metadata_with_all_fields(self) -> None:
        metadata = ReportMetadata(
            report_type="validation",
            engine_version="0.2.0",
            generated_at="2024-01-01T00:00:00Z",
            execution_time_ms=150.5,
            config={"threshold": 0.05},
        )
        assert metadata.execution_time_ms == 150.5
        assert metadata.config["threshold"] == 0.05


class TestBaseReport:
    def test_create_report(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema)
        metadata = ReportMetadata(report_type="profile")
        report = BaseReport(dataset=dataset, metadata=metadata)
        assert report.dataset == dataset
        assert report.metadata.report_type == "profile"
        assert report.issues == []
        assert report.recommendations == []

    def test_report_with_issues(self) -> None:
        from dataforge.core.issue import Issue
        from dataforge.core.severity import Severity

        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema)
        metadata = ReportMetadata(report_type="validation")
        issues = [
            Issue(
                code="VAL-001",
                severity=Severity.HIGH.value,
                title="test",
                description="test",
            )
        ]
        report = BaseReport(dataset=dataset, metadata=metadata, issues=issues)
        assert len(report.issues) == 1

    def test_report_with_recommendations(self) -> None:
        schema = Schema(fields=[])
        dataset = Dataset(schema=schema)
        metadata = ReportMetadata(report_type="quality")
        report = BaseReport(
            dataset=dataset,
            metadata=metadata,
            recommendations=["Fix nulls", "Review outliers"],
        )
        assert len(report.recommendations) == 2
