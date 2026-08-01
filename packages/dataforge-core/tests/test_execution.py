import pytest
from dataforge.core.execution import ExecutionContext


class TestExecutionContext:
    def test_create_context(self) -> None:
        ctx = ExecutionContext()
        assert ctx.execution_id is not None
        assert len(ctx.execution_id) > 0
        assert ctx.trace_id is None

    def test_create_with_trace_id(self) -> None:
        ctx = ExecutionContext(trace_id="trace-123")
        assert ctx.trace_id == "trace-123"

    def test_unique_execution_ids(self) -> None:
        ctx1 = ExecutionContext()
        ctx2 = ExecutionContext()
        assert ctx1.execution_id != ctx2.execution_id

    def test_context_manager(self) -> None:
        ctx = ExecutionContext()
        with ctx:
            assert ctx.started_at is not None
        # No exception raised, context exits cleanly

    def test_context_manager_with_exception(self) -> None:
        ctx = ExecutionContext()
        with pytest.raises(ValueError):
            with ctx:
                raise ValueError("test error")

    def test_log_method(self) -> None:
        ctx = ExecutionContext()
        with ctx:
            ctx.log("test message")

    def test_error_method(self) -> None:
        ctx = ExecutionContext()
        with ctx:
            ctx.error("test error")

    def test_metadata(self) -> None:
        ctx = ExecutionContext(metadata={"key": "value"})
        assert ctx.metadata["key"] == "value"
