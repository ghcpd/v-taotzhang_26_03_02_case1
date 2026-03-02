# Trace Decorator Signature Preservation Fix

## 🧩 Problem

When using `@sentry_sdk.tracing.trace`, the decorator wraps the target function using a generic `(*args, **kwargs)` wrapper. As a result, Python introspection tools like `inspect.getcallargs()` incorrectly report the signature as:

```python
{'args': ..., 'kwargs': ...}
```

instead of the original parameter names (e.g., `{'a': 1, 'b': 2, 'c': 3}`). This breaks tooling that relies on accurate function signatures.

## ✅ Fix Implemented

In `basecode/sentry_sdk/tracing_utils.py`, the wrapper returned by `start_child_span_decorator` now preserves the original function signature by assigning:

```python
func_with_tracing.__signature__ = inspect.signature(func)
```

This ensures that introspection utilities (including `inspect.getcallargs()` and `inspect.signature()`) behave as if the function were not wrapped.

## ✅ Verification

A test script was provided (`test_trace_decorator.py`). After the fix, running:

```bash
python test_trace_decorator.py
```

now reports:

- PASS: Sync function signature preserved
- PASS: Async function signature preserved
- PASS: Function with defaults signature preserved

## 📌 Files Changed

- `basecode/sentry_sdk/tracing_utils.py` (signature preservation)
- `README.md` (this file)
