import pytest
from dataforge.core.issue import Issue
from dataforge.core.severity import Severity


class TestIssue:
    def test_create_issue(self) -> None:
        issue = Issue(
            code="PROF-NULL-001",
            severity=Severity.MEDIUM.value,
            title="High null count",
            description="Column has too many nulls",
        )
        assert issue.code == "PROF-NULL-001"
        assert issue.severity == "medium"
        assert issue.title == "High null count"

    def test_empty_code_raises(self) -> None:
        with pytest.raises(ValueError, match="code"):
            Issue(
                code="",
                severity=Severity.LOW.value,
                title="test",
                description="test",
            )

    def test_empty_title_raises(self) -> None:
        with pytest.raises(ValueError, match="title"):
            Issue(
                code="TEST-001",
                severity=Severity.LOW.value,
                title="",
                description="test",
            )

    def test_empty_description_raises(self) -> None:
        with pytest.raises(ValueError, match="description"):
            Issue(
                code="TEST-001",
                severity=Severity.LOW.value,
                title="test",
                description="",
            )

    def test_issue_with_evidence(self) -> None:
        issue = Issue(
            code="PROF-NULL-001",
            severity=Severity.HIGH.value,
            title="High null count",
            description="Column has too many nulls",
            evidence={"null_count": 500, "null_pct": 50.0},
        )
        assert issue.evidence["null_count"] == 500

    def test_issue_with_affected_columns(self) -> None:
        issue = Issue(
            code="PROF-NULL-001",
            severity=Severity.MEDIUM.value,
            title="High null count",
            description="Column has too many nulls",
            affected_columns=["email", "phone"],
        )
        assert len(issue.affected_columns) == 2

    def test_issue_with_recommendation(self) -> None:
        issue = Issue(
            code="PROF-NULL-001",
            severity=Severity.LOW.value,
            title="High null count",
            description="Column has too many nulls",
            recommendation="Consider filling nulls with defaults",
        )
        assert issue.recommendation is not None
