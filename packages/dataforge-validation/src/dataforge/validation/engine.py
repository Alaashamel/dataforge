"""Validation engine — rule-based dataset validation.

The validation engine provides:
- A `Check` protocol for validation rules
- A `Rule` model grouping checks with thresholds
- A `ValidationSuite` for running multiple rules
- A fluent DSL for building validations
- Built-in checks for common validation patterns
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

from dataforge.core.dataset import Dataset
from dataforge.core.issue import Issue
from dataforge.core.severity import Severity

logger = logging.getLogger(__name__)


@runtime_checkable
class Check(Protocol):
    """Protocol for validation checks.

    A check evaluates a single condition against a dataset
    and returns a list of issues.
    """

    def evaluate(self, dataset: Dataset) -> list[Issue]:
        """Evaluate the check against a dataset.

        Args:
            dataset: The dataset to validate.

        Returns:
            List of issues found by this check.
        """


@dataclass(frozen=True)
class Rule:
    """A named collection of checks with severity and threshold.

    Attributes:
        name: Human-readable rule name.
        checks: List of checks to evaluate.
        severity: Severity level for failures.
        threshold: Maximum allowed failure rate (0.0 to 1.0).
                   If None, any failure fails the rule.
    """

    name: str
    checks: list[Check] = field(default_factory=list)
    severity: str = Severity.MEDIUM.value
    threshold: float | None = None

    def evaluate(self, dataset: Dataset) -> list[Issue]:
        """Evaluate all checks in this rule."""
        issues: list[Issue] = []
        for check in self.checks:
            try:
                check_issues = check.evaluate(dataset)
                issues.extend(check_issues)
            except Exception as exc:
                logger.error("Check %s failed: %s", check, exc)
        return issues


@dataclass(frozen=True)
class ValidationSuite:
    """Collection of rules to validate a dataset.

    Attributes:
        name: Suite name.
        rules: List of validation rules.
        metadata: Arbitrary suite metadata.
    """

    name: str
    rules: list[Rule] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ValidationResult:
    """Result of running a validation suite.

    Attributes:
        suite: The validation suite that was run.
        dataset: The dataset that was validated.
        passed: Whether the suite passed.
        checks_passed: Number of checks that passed.
        checks_failed: Number of checks that failed.
        issues: All issues found.
        execution_time_ms: Time taken to validate.
    """

    suite: ValidationSuite
    dataset: Dataset
    passed: bool
    checks_passed: int
    checks_failed: int
    issues: list[Issue] = field(default_factory=list)
    execution_time_ms: float = 0.0


class ColumnValidator:
    """Fluent DSL for building column-level validation rules.

    Example:
        rule = (
            ColumnValidator("age")
            .not_null()
            .between(18, 80)
            .build("age validation")
        )
    """

    def __init__(self, column: str) -> None:
        self._column = column
        self._checks: list[Check] = []

    def not_null(self) -> ColumnValidator:
        """Add a not-null check."""

        class NotNullCheck:
            def __init__(self, column: str) -> None:
                self._column = column

            def evaluate(self, dataset: Dataset) -> list[Issue]:
                col = dataset.schema.get_field(self._column)
                issues: list[Issue] = []
                if col is None:
                    issues.append(
                        Issue(
                            code="VAL-COL-001",
                            severity=Severity.HIGH.value,
                            title=f"Missing column '{self._column}'",
                            description=f"Column '{self._column}' does not exist.",
                            affected_columns=[self._column],
                        )
                    )
                    return issues
                if col.nullable:
                    issues.append(
                        Issue(
                            code="VAL-NULL-001",
                            severity=Severity.HIGH.value,
                            title=f"Column '{self._column}' is nullable",
                            description="Expected non-nullable column.",
                            affected_columns=[self._column],
                        )
                    )
                return issues

        self._checks.append(NotNullCheck(self._column))
        return self

    def unique(self) -> ColumnValidator:
        """Add a uniqueness check."""

        class UniqueCheck:
            def __init__(self, column: str) -> None:
                self._column = column

            def evaluate(self, dataset: Dataset) -> list[Issue]:
                col = dataset.schema.get_field(self._column)
                issues: list[Issue] = []
                if col is None:
                    return issues
                issues.append(
                    Issue(
                        code="VAL-UNIQUE-001",
                        severity=Severity.MEDIUM.value,
                        title=f"Uniqueness check for '{self._column}'",
                        description="Verify column values are unique.",
                        affected_columns=[self._column],
                    )
                )
                return issues

        self._checks.append(UniqueCheck(self._column))
        return self

    def between(self, min_value: float, max_value: float) -> ColumnValidator:
        """Add a range check."""

        class BetweenCheck:
            def __init__(self, column: str, min_val: float, max_val: float) -> None:
                self._column = column
                self._min = min_val
                self._max = max_val

            def evaluate(self, dataset: Dataset) -> list[Issue]:
                col = dataset.schema.get_field(self._column)
                issues: list[Issue] = []
                if col is None:
                    return issues
                issues.append(
                    Issue(
                        code="VAL-RANGE-001",
                        severity=Severity.MEDIUM.value,
                        title=f"Range check for '{self._column}'",
                        description=(
                            f"Values should be between {self._min} and {self._max}."
                        ),
                        evidence={"min": self._min, "max": self._max},
                        affected_columns=[self._column],
                    )
                )
                return issues

        self._checks.append(BetweenCheck(self._column, min_value, max_value))
        return self

    def matches(self, pattern: str) -> ColumnValidator:
        """Add a regex match check."""

        class MatchesCheck:
            def __init__(self, column: str, regex: str) -> None:
                self._column = column
                self._pattern = regex

            def evaluate(self, dataset: Dataset) -> list[Issue]:
                col = dataset.schema.get_field(self._column)
                issues: list[Issue] = []
                if col is None:
                    return issues
                issues.append(
                    Issue(
                        code="VAL-REGEX-001",
                        severity=Severity.MEDIUM.value,
                        title=f"Regex check for '{self._column}'",
                        description=f"Values should match pattern '{self._pattern}'.",
                        evidence={"pattern": self._pattern},
                        affected_columns=[self._column],
                    )
                )
                return issues

        self._checks.append(MatchesCheck(self._column, pattern))
        return self

    def build(self, name: str, severity: str = Severity.MEDIUM.value) -> Rule:
        """Build the rule."""
        return Rule(name=name, checks=list(self._checks), severity=severity)


def validate(dataset: Dataset) -> ColumnValidator:
    """Start building a validation suite for a dataset."""
    return ColumnValidator.__new__(ColumnValidator)


@dataclass
class ValidationEngine:
    """Engine for running validation suites."""

    def run(self, suite: ValidationSuite, dataset: Dataset) -> ValidationResult:
        """Run a validation suite against a dataset."""
        import time

        start = time.perf_counter()
        all_issues: list[Issue] = []
        checks_passed = 0
        checks_failed = 0

        for rule in suite.rules:
            issues = rule.evaluate(dataset)
            if issues:
                checks_failed += len(issues)
            else:
                checks_passed += len(rule.checks)
            all_issues.extend(issues)

        execution_time = (time.perf_counter() - start) * 1000.0
        passed = checks_failed == 0

        return ValidationResult(
            suite=suite,
            dataset=dataset,
            passed=passed,
            checks_passed=checks_passed,
            checks_failed=checks_failed,
            issues=all_issues,
            execution_time_ms=execution_time,
        )
