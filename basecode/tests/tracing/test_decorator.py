from unittest import mock

import inspect
import pytest

from sentry_sdk.tracing_utils import start_child_span_decorator
from sentry_sdk.utils import logger
from tests.conftest import patch_start_tracing_child


def my_example_function():
    return "return_of_sync_function"


async def my_async_example_function():
    return "return_of_async_function"


@pytest.mark.forked
def test_trace_decorator():
    with patch_start_tracing_child() as fake_start_child:
        result = my_example_function()
        fake_start_child.assert_not_called()
        assert result == "return_of_sync_function"

        result2 = start_child_span_decorator(my_example_function)()
        fake_start_child.assert_called_once_with(
            op="function", description="test_decorator.my_example_function"
        )
        assert result2 == "return_of_sync_function"


def test_trace_decorator_no_trx():
    with patch_start_tracing_child(fake_transaction_is_none=True):
        with mock.patch.object(logger, "warning", mock.Mock()) as fake_warning:
            result = my_example_function()
            fake_warning.assert_not_called()
            assert result == "return_of_sync_function"

            result2 = start_child_span_decorator(my_example_function)()
            fake_warning.assert_called_once_with(
                "Can not create a child span for %s. "
                "Please start a Sentry transaction before calling this function.",
                "test_decorator.my_example_function",
            )
            assert result2 == "return_of_sync_function"


@pytest.mark.forked
@pytest.mark.asyncio
async def test_trace_decorator_async():
    with patch_start_tracing_child() as fake_start_child:
        result = await my_async_example_function()
        fake_start_child.assert_not_called()
        assert result == "return_of_async_function"

        result2 = await start_child_span_decorator(my_async_example_function)()
        fake_start_child.assert_called_once_with(
            op="function",
            description="test_decorator.my_async_example_function",
        )
        assert result2 == "return_of_async_function"


@pytest.mark.asyncio
async def test_trace_decorator_async_no_trx():
    with patch_start_tracing_child(fake_transaction_is_none=True):
        with mock.patch.object(logger, "warning", mock.Mock()) as fake_warning:
            result = await my_async_example_function()
            fake_warning.assert_not_called()
            assert result == "return_of_async_function"

            result2 = await start_child_span_decorator(my_async_example_function)()
            fake_warning.assert_called_once_with(
                "Can not create a child span for %s. "
                "Please start a Sentry transaction before calling this function.",
                "test_decorator.my_async_example_function",
            )
            assert result2 == "return_of_async_function"


# ---------------------------------------------------------------------------
# Additional tests for signature preservation
# ---------------------------------------------------------------------------

def test_trace_decorator_preserves_sync_signature():
    def foo(a, b, c):
        return a + b + c

    wrapped = start_child_span_decorator(foo)
    orig_args = inspect.getcallargs(foo, 1, 2, 3)
    wrapped_args = inspect.getcallargs(wrapped, 1, 2, 3)
    assert orig_args == wrapped_args


def test_trace_decorator_preserves_async_signature():
    async def foo(x, y, z):
        return x * y * z

    wrapped = start_child_span_decorator(foo)
    orig_args = inspect.getcallargs(foo, 10, 20, 30)
    wrapped_args = inspect.getcallargs(wrapped, 10, 20, 30)
    assert orig_args == wrapped_args


def test_trace_decorator_preserves_defaults():
    def foo(name, count=10, flag=True):
        return f"{name}: {count}, {flag}"

    wrapped = start_child_span_decorator(foo)
    orig_args = inspect.getcallargs(foo, "test")
    wrapped_args = inspect.getcallargs(wrapped, "test")
    assert orig_args == wrapped_args
