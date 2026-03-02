# Fix for @sentry_sdk.tracing.trace Decorator Signature Preservation

## Problem

The `@sentry_sdk.tracing.trace` decorator was not preserving the original function's signature. When using `inspect.getcallargs()` on a decorated function, it would return `{'args': ..., 'kwargs': ...}` instead of the actual named parameters like `{'a': 1, 'b': 2, 'c': 3}`. This broke tools and frameworks that rely on function introspection.

### Example of the Issue

```python
import sentry_sdk
import inspect

sentry_sdk.init(traces_sample_rate=1.0)

# Original function with named parameters
def my_func(a, b, c):
    return a + b + c

# Decorated function
@sentry_sdk.tracing.trace
def decorated_func(a, b, c):
    return a + b + c

# Before the fix:
inspect.getcallargs(my_func, 1, 2, 3)        # {'a': 1, 'b': 2, 'c': 3}
inspect.getcallargs(decorated_func, 1, 2, 3) # {'args': (1, 2, 3), 'kwargs': {}} ❌

# After the fix:
inspect.getcallargs(decorated_func, 1, 2, 3) # {'a': 1, 'b': 2, 'c': 3} ✅
```

## Root Cause

The decorator used `@wraps(func)` which copies metadata like `__name__`, `__doc__`, and `__wrapped__`, but it didn't preserve the `__signature__` attribute. When `inspect.getcallargs()` inspected the decorated function, it saw the wrapper's signature with `*args, **kwargs` instead of the original function's named parameters.

## Solution

The fix modifies the `start_child_span_decorator` function in [sentry_sdk/tracing_utils.py](basecode/sentry_sdk/tracing_utils.py#L618) to explicitly preserve the original function's signature by setting the `__signature__` attribute on both synchronous and asynchronous wrapper functions:

```python
# Preserve the original function's signature for introspection
func_with_tracing.__signature__ = inspect.signature(func)
```

This is done after applying `@wraps(func)` and ensures that introspection tools can correctly identify the original parameter names and defaults.

### Changes Made

**File: `basecode/sentry_sdk/tracing_utils.py`**
- Lines 618-673: Modified the `start_child_span_decorator` function to add `__signature__` preservation for both async and sync wrapper functions

## Verification

The fix has been verified with the test script `test_trace_decorator.py`, which tests:

1. **Sync function signature preservation** - Verifies named parameters are preserved in decorated sync functions
2. **Async function signature preservation** - Verifies named parameters are preserved in decorated async functions
3. **Function with defaults signature preservation** - Verifies default parameter values are preserved

All tests pass successfully:
```
Testing trace decorator function signature preservation
============================================================
PASS: Sync function signature preserved
PASS: Async function signature preserved
PASS: Function with defaults signature preserved
============================================================
All tests passed!
```

## Impact

This fix ensures that:
- Tools using `inspect.getcallargs()` work correctly with decorated functions
- IDEs can provide accurate parameter information and auto-completion for decorated functions
- Frameworks that rely on function introspection (e.g., logging, debugging, dependency injection) work correctly
- Both synchronous and asynchronous decorated functions maintain their signature integrity
- Default parameter values are properly recognized

## Backward Compatibility

This change is fully backward compatible. It only adds metadata to the wrapper function without changing its behavior. Existing code using the decorator will continue to work exactly as before, with the added benefit of proper signature preservation.
