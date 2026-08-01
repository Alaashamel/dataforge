import json

from dataforge.core.dataset import Dataset
from dataforge.core.issue import Issue
from dataforge.core.reporting import (
    BaseReport,
    DriftReport,
    MLHealthReport,
    ReportMetadata,
    ValidationReport,
)
from dataforge.core.schema import FieldSchema, FieldType, Schema
from dataforge.core.serialization import to_dict, to_json
from dataforge.core.severity import Severity


class TestSerialization:
    def test_to_json_produces_valid_json(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema, row_count=10)
        metadata = ReportMetadata(report_type="profile")
        report = BaseReport(dataset=dataset, metadata=metadata)
        json_str = to_json(report)
        parsed = json.loads(json_str)
        assert parsed["metadata"]["report_type"] == "profile"

    def test_to_dict_produces_dict(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema, row_count=10)
        metadata = ReportMetadata(report_type="profile")
        report = BaseReport(dataset=dataset, metadata=metadata)
        data = to_dict(report)
        assert isinstance(data, dict)
        assert data["metadata"]["report_type"] == "profile"

    def test_validation_report_serialization(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema)
        metadata = ReportMetadata(report_type="validation")
        report = ValidationReport(
            dataset=dataset,
            metadata=metadata,
            suite_name="test-suite",
            passed=True,
            checks_passed=5,
            checks_failed=0,
        )
        data = to_dict(report)
        assert data["suite_name"] == "test-suite"
        assert data["passed"] is True

    def test_drift_report_serialization(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema)
        metadata = ReportMetadata(report_type="drift")
        report = DriftReport(
            dataset=dataset,
            metadata=metadata,
            overall_drift_score=0.15,
            column_drifts=[{"column": "id", "psi": 0.02}],
        )
        data = to_dict(report)
        assert data["overall_drift_score"] == 0.15
        assert len(data["column_drifts"]) == 1

    def test_ml_health_report_serialization(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema)
        metadata = ReportMetadata(report_type="ml_health")
        report = MLHealthReport(
            dataset=dataset,
            metadata=metadata,
            target_column="target",
            health_score=85.5,
            dimensions={"completeness": 90.0, "validity": 80.0},
        )
        data = to_dict(report)
        assert data["target_column"] == "target"
        assert data["health_score"] == 85.5


class TestValidationReport:
    def test_create_validation_report(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema)
        metadata = ReportMetadata(report_type="validation")
        report = ValidationReport(
            dataset=dataset,
            metadata=metadata,
            suite_name="my-suite",
        )
        assert report.suite_name == "my-suite"
        assert report.passed is False

    def test_validation_report_with_issues(self) -> None:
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
        report = ValidationReport(
            dataset=dataset,
            metadata=metadata,
            issues=issues,
        )
        assert len(report.issues) == 1


class TestDriftReport:
    def test_create_drift_report(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema)
        metadata = ReportMetadata(report_type="drift")
        report = DriftReport(
            dataset=dataset,
            metadata=metadata,
            overall_drift_score=0.5,
        )
        assert report.overall_drift_score == 0.5

    def test_drift_report_with_column_drifts(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema)
        metadata = ReportMetadata(report_type="drift")
        report = DriftReport(
            dataset=dataset,
            metadata=metadata,
            column_drifts=[
                {"column": "a", "psi": 0.1},
                {"column": "b", "ks": 0.05},
            ],
        )
        assert len(report.column_drifts) == 2


class TestMLHealthReport:
    def test_create_ml_health_report(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema)
        metadata = ReportMetadata(report_type="ml_health")
        report = MLHealthReport(
            dataset=dataset,
            metadata=metadata,
            health_score=90.0,
        )
        assert report.health_score == 90.0

    def test_ml_health_report_with_findings(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema)
        metadata = ReportMetadata(report_type="ml_health")
        findings = [
            {"code": "ML-001", "severity": "high", "message": "Target leakage"}
        ]
        report = MLHealthReport(
            dataset=dataset,
            metadata=metadata,
            findings=findings,
        )
        assert len(report.findings) == 1
