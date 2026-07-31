import pytest

from dataforge.core.exceptions import (
    ConfigurationError,
    DataForgeError,
    DataSourceError,
    ExecutionError,
    PluginError,
    SchemaError,
    ValidationError,
)


class TestDataForgeErrorBase:
    """Test the base DataForgeError class."""

    def test_default_message(self) -> None:
        err = DataForgeError()
        assert "An unexpected error occurred" in str(err)

    def test_custom_message(self) -> None:
        err = DataForgeError(message="something broke")
        assert "something broke" in str(err)

    def test_error_code_in_str(self) -> None:
        err = DataForgeError()
        assert "[DF000]" in str(err)

    def test_details_in_str(self) -> None:
        err = DataForgeError(details={"key": "value"})
        assert "key" in str(err)
        assert "value" in str(err)

    def test_no_details_omitted(self) -> None:
        err = DataForgeError()
        assert "Details" not in str(err)

    def test_inherits_from_exception(self) -> None:
        err = DataForgeError()
        assert isinstance(err, Exception)


class TestSpecificExceptions:
    """Test that subclass exceptions carry the correct error codes."""

    @pytest.mark.parametrize(
        "cls,code",
        [
            (ConfigurationError, "DF101"),
            (DataSourceError, "DF201"),
            (SchemaError, "DF301"),
            (ValidationError, "DF302"),
            (ExecutionError, "DF401"),
            (PluginError, "DF501"),
        ],
    )
    def test_error_codes(self, cls: type, code: str) -> None:
        err = cls()
        assert f"[{code}]" in str(err)

    @pytest.mark.parametrize(
        "cls",
        [
            ConfigurationError,
            DataSourceError,
            SchemaError,
            ValidationError,
            ExecutionError,
            PluginError,
        ],
    )
    def test_all_inherit_from_base(self, cls: type) -> None:
        err = cls()
        assert isinstance(err, DataForgeError)

    def test_custom_message_on_subclass(self) -> None:
        err = ConfigurationError(message="bad config")
        assert "bad config" in str(err)
        assert "[DF101]" in str(err)
