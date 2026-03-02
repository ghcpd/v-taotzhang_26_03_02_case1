# Trace Decorator Signature Preservation Fix

## ✅ What was fixed
The `@sentry_sdk.tracing.trace` decorator wraps target functions using a generic `(*args, **kwargs)` wrapper. This caused `inspect.getcallargs()` (and other introspection tools) to report the wrapper signature instead of the original function signature.

To fix this, the wrapper now explicitly sets `__signature__` to the original function's signature. This ensures introspection tools see the correct parameters (e.g., `a`, `b`, `c`) instead of `args`/`kwargs`.

## 🧪 How to verify
Run the provided test script:

```bash
python test_trace_decorator.py
```

All tests should pass and confirm that signatures are preserved for:
- synchronous functions
- async functions
- functions with default parameter values

## 🔍 Files changed
- `basecode/sentry_sdk/tracing_utils.py` (fixed signature preservation in `start_child_span_decorator`)
