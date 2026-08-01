
from dataforge.core.dataset import Dataset
from dataforge.core.schema import FieldSchema, FieldType, Schema
from dataforge.validation import (
    ColumnValidator,
    Rule,
    ValidationEngine,
    ValidationResult,
    ValidationSuite,
)


class TestValidationSuite:
    def test_create_suite(self) -> None:
        suite = ValidationSuite(name="test-suite")
        assert suite.name == "test-suite"
        assert suite.rules == []

    def test_suite_with_rules(self) -> None:
        rule = Rule(name="test-rule")
        suite = ValidationSuite(name="test-suite", rules=[rule])
        assert len(suite.rules) == 1


class TestRule:
    def test_create_rule(self) -> None:
        rule = Rule(name="test-rule")
        assert rule.name == "test-rule"
        assert rule.checks == []

    def test_rule_evaluate_returns_issues(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema, row_count=10)
        rule = Rule(name="test-rule")
        issues = rule.evaluate(dataset)
        assert issues == []


class TestColumnValidator:
    def test_not_null_check(self) -> None:
        schema = Schema(
            fields=[
                FieldSchema(
                    name="id", field_type=FieldType.INTEGER, nullable=False
                )
            ]
        )
        dataset = Dataset(schema=schema, row_count=10)
        rule = ColumnValidator("id").not_null().build("id not null")
        issues = rule.evaluate(dataset)
        assert len(issues) == 0

    def test_not_null_check_missing_column(self) -> None:
        schema = Schema(fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)])
        dataset = Dataset(schema=schema, row_count=10)
        rule = ColumnValidator("missing").not_null().build("missing not null")
        issues = rule.evaluate(dataset)
        assert len(issues) == 1
        assert issues[0].code == "VAL-COL-001"

    def test_unique_check(self) -> None:
        schema = Schema(
            fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)]
        )
        dataset = Dataset(schema=schema, row_count=10)
        rule = ColumnValidator("id").unique().build("id unique")
        issues = rule.evaluate(dataset)
        assert len(issues) == 1
        assert issues[0].code == "VAL-UNIQUE-001"

    def test_between_check(self) -> None:
        schema = Schema(
            fields=[FieldSchema(name="age", field_type=FieldType.INTEGER)]
        )
        dataset = Dataset(schema=schema, row_count=10)
        rule = ColumnValidator("age").between(18, 80).build("age range")
        issues = rule.evaluate(dataset)
        assert len(issues) == 1
        assert issues[0].code == "VAL-RANGE-001"

    def test_matches_check(self) -> None:
        schema = Schema(
            fields=[FieldSchema(name="email", field_type=FieldType.STRING)]
        )
        dataset = Dataset(schema=schema, row_count=10)
        rule = (
            ColumnValidator("email")
            .matches(r"^[a-z]+@test\.com$")
            .build("email format")
        )
        issues = rule.evaluate(dataset)
        assert len(issues) == 1
        assert issues[0].code == "VAL-REGEX-001"

    def test_chain_multiple_checks(self) -> None:
        schema = Schema(
            fields=[
                FieldSchema(name="age", field_type=FieldType.INTEGER, nullable=False),
                FieldSchema(name="email", field_type=FieldType.STRING),
            ]
        )
        dataset = Dataset(schema=schema, row_count=10)
        rule = (
            ColumnValidator("age")
            .not_null()
            .between(18, 80)
            .build("age validation")
        )
        issues = rule.evaluate(dataset)
        assert len(issues) == 1
        assert issues[0].code == "VAL-RANGE-001"


class TestValidationEngine:
    def test_run_suite(self) -> None:
        schema = Schema(
            fields=[
                FieldSchema(
                    name="id", field_type=FieldType.INTEGER, nullable=False
                )
            ],
        )
        dataset = Dataset(schema=schema, row_count=10)
        rule = ColumnValidator("id").not_null().build("id not null")
        suite = ValidationSuite(name="test-suite", rules=[rule])
        engine = ValidationEngine()
        result = engine.run(suite, dataset)
        assert isinstance(result, ValidationResult)
        assert result.suite == suite

    def test_run_suite_passed(self) -> None:
        schema = Schema(
            fields=[
                FieldSchema(
                    name="id", field_type=FieldType.INTEGER, nullable=False
                )
            ]
        )
        dataset = Dataset(schema=schema, row_count=10)
        rule = ColumnValidator("id").not_null().build("id not null")
        suite = ValidationSuite(name="test-suite", rules=[rule])
        engine = ValidationEngine()
        result = engine.run(suite, dataset)
        assert result.passed is True
        assert result.checks_failed == 0

    def test_run_suite_failed(self) -> None:
        schema = Schema(
            fields=[FieldSchema(name="id", field_type=FieldType.INTEGER)]
        )
        dataset = Dataset(schema=schema, row_count=10)
        rule = ColumnValidator("missing").not_null().build("missing not null")
        suite = ValidationSuite(name="test-suite", rules=[rule])
        engine = ValidationEngine()
        result = engine.run(suite, dataset)
        assert result.passed is False
        assert result.checks_failed > 0
