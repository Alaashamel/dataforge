
from dataforge.core.exceptions import ConfigurationError
from dataforge.core.result import Result


class TestResult:
    def test_ok_creates_success(self) -> None:
        result = Result.ok(42)
        assert result.success is True
        assert result.value == 42
        assert result.error is None

    def test_ok_with_metadata(self) -> None:
        result = Result.ok(42, source="test")
        assert result.metadata["source"] == "test"

    def test_fail_creates_failure(self) -> None:
        error = ConfigurationError("bad config")
        result = Result.fail(error)
        assert result.success is False
        assert result.value is None
        assert result.error is error

    def test_fail_with_metadata(self) -> None:
        error = ConfigurationError("bad config")
        result = Result.fail(error, source="test")
        assert result.metadata["source"] == "test"

    def test_result_with_issues(self) -> None:
        from dataforge.core.issue import Issue
        from dataforge.core.severity import Severity

        issue = Issue(
            code="TEST-001",
            severity=Severity.LOW.value,
            title="test",
            description="test",
        )
        result = Result.ok(42, issues=[issue])
        assert len(result.issues) == 1
        assert result.issues[0].code == "TEST-001"
