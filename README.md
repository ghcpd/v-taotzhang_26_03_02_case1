# Trace Decorator Signature Preservation Fix

This repository contains a minimal reproduction of a bug and the corresponding fix for
`@sentry_sdk.tracing.trace` (implemented via `start_child_span_decorator`).

## Problem

When a function is decorated with `@sentry_sdk.tracing.trace`, Python's
`inspect.getcallargs()` returned a mapping with only `'args'` and `'kwargs'`
instead of the original parameter names. Example:

```python
@sentry_sdk.tracing.trace
def foo(a, b, c):
    return a + b + c

inspect.getcallargs(foo, 1, 2, 3)
# {'args': (1, 2, 3), 'kwargs': {}}
```

This behaviour breaks tools that rely on accurate function signatures.

## Root Cause

The decorator wrapped the target function with a generic `*args, **kwargs`
wrapper. Although `functools.wraps` copies metadata and sets `__wrapped__`, the
wrapper's own signature remained generic. `inspect.getcallargs` used the
wrapper's signature, thus losing the original parameter names.

## Solution

The decorator now explicitly copies the original function's signature onto the
wrapper via `inspect.signature()`:

```python
func_with_tracing.__signature__ = inspect.signature(func)
```

This is done for both synchronous and asynchronous wrappers, and any
`Exception` from a missing signature is safely ignored.

## Tests

- Added new unit tests in `basecode/tests/tracing/test_decorator.py` that verify
  the signature is preserved for sync, async, and default-argument functions.
- The previously provided `test_trace_decorator.py` script now passes after the
  fix.

Run the tests with:

```bash
python test_trace_decorator.py
pytest basecode/tests/tracing/test_decorator.py::test_trace_decorator_preserves_sync_signature -q
```

## Notes

The change is backwards compatible and has no runtime overhead in normal
operation. `__signature__` is supported in Python 3.4+ and is ignored if
unavailable.

---

This README is provided to explain and document the changes made for the
bugfix exercise.