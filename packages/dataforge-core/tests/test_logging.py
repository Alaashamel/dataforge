import json
import logging

from dataforge.core.logging import (
    JSONFormatter,
    configure_logging,
    execution_id_ctx,
    get_logger,
    trace_id_ctx,
)


class TestJSONFormatter:
    """Test the structured JSON log formatter."""

    def test_format_produces_valid_json(self) -> None:
        formatter = JSONFormatter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="hello world",
            args=(),
            exc_info=None,
        )
        output = formatter.format(record)
        parsed = json.loads(output)
        assert parsed["message"] == "hello world"
        assert parsed["level"] == "INFO"
        assert parsed["logger"] == "test"
        assert "timestamp" in parsed

    def test_format_includes_trace_id(self) -> None:
        token = trace_id_ctx.set("abc-123")
        try:
            formatter = JSONFormatter()
            record = logging.LogRecord(
                name="test",
                level=logging.INFO,
                pathname="test.py",
                lineno=1,
                msg="traced",
                args=(),
                exc_info=None,
            )
            output = formatter.format(record)
            parsed = json.loads(output)
            assert parsed["trace_id"] == "abc-123"
        finally:
            trace_id_ctx.reset(token)

    def test_format_includes_execution_id(self) -> None:
        token = execution_id_ctx.set("exec-456")
        try:
            formatter = JSONFormatter()
            record = logging.LogRecord(
                name="test",
                level=logging.INFO,
                pathname="test.py",
                lineno=1,
                msg="executing",
                args=(),
                exc_info=None,
            )
            output = formatter.format(record)
            parsed = json.loads(output)
            assert parsed["execution_id"] == "exec-456"
        finally:
            execution_id_ctx.reset(token)

    def test_format_omits_trace_id_when_not_set(self) -> None:
        formatter = JSONFormatter()
        record = logging.LogRecord(
            name="test",
            level=logging.WARNING,
            pathname="test.py",
            lineno=1,
            msg="no trace",
            args=(),
            exc_info=None,
        )
        output = formatter.format(record)
        parsed = json.loads(output)
        assert "trace_id" not in parsed


class TestConfigureLogging:
    """Test the configure_logging helper."""

    def test_configure_sets_level(self) -> None:
        configure_logging(level="DEBUG", log_format="TEXT")
        root = logging.getLogger()
        assert root.level == logging.DEBUG

    def test_configure_json_format(self) -> None:
        configure_logging(level="INFO", log_format="JSON")
        root = logging.getLogger()
        assert len(root.handlers) > 0
        assert isinstance(root.handlers[0].formatter, JSONFormatter)

    def test_configure_text_format(self) -> None:
        configure_logging(level="INFO", log_format="TEXT")
        root = logging.getLogger()
        assert len(root.handlers) > 0
        assert not isinstance(root.handlers[0].formatter, JSONFormatter)


class TestGetLogger:
    """Test the get_logger convenience function."""

    def test_returns_named_logger(self) -> None:
        logger = get_logger("dataforge.core.test")
        assert logger.name == "dataforge.core.test"
        assert isinstance(logger, logging.Logger)
