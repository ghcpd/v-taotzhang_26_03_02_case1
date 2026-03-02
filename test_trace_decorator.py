"""
Test script to verify that the trace decorator preserves function signature.
"""
import sys
import inspect

# Add basecode to path
sys.path.insert(0, 'basecode')

import sentry_sdk


def test_sync_function_signature_preserved():
    """Test that decorated sync function keeps its original signature."""
    sentry_sdk.init(traces_sample_rate=1.0)
    
    def original_function(a, b, c):
        return a + b + c
    
    @sentry_sdk.tracing.trace
    def decorated_function(a, b, c):
        return a + b + c
    
    # Get call args for both functions
    original_args = inspect.getcallargs(original_function, 1, 2, 3)
    decorated_args = inspect.getcallargs(decorated_function, 1, 2, 3)
    
    # Signatures should match
    assert original_args == decorated_args, (
        f"Function signature changed after decoration. "
        f"Original: {original_args}, Decorated: {decorated_args}"
    )
    
    # Verify named parameters are preserved
    assert 'a' in decorated_args, "Parameter 'a' should be preserved in signature"
    assert 'b' in decorated_args, "Parameter 'b' should be preserved in signature"
    assert 'c' in decorated_args, "Parameter 'c' should be preserved in signature"
    
    print("PASS: Sync function signature preserved")


def test_async_function_signature_preserved():
    """Test that decorated async function keeps its original signature."""
    sentry_sdk.init(traces_sample_rate=1.0)
    
    async def original_async_function(x, y, z):
        return x * y * z
    
    @sentry_sdk.tracing.trace
    async def decorated_async_function(x, y, z):
        return x * y * z
    
    # Get call args for both functions
    original_args = inspect.getcallargs(original_async_function, 10, 20, 30)
    decorated_args = inspect.getcallargs(decorated_async_function, 10, 20, 30)
    
    # Signatures should match
    assert original_args == decorated_args, (
        f"Async function signature changed after decoration. "
        f"Original: {original_args}, Decorated: {decorated_args}"
    )
    
    # Verify named parameters are preserved
    assert 'x' in decorated_args, "Parameter 'x' should be preserved in signature"
    assert 'y' in decorated_args, "Parameter 'y' should be preserved in signature"
    assert 'z' in decorated_args, "Parameter 'z' should be preserved in signature"
    
    print("PASS: Async function signature preserved")


def test_function_with_defaults_signature_preserved():
    """Test that decorated function with default params keeps its signature."""
    sentry_sdk.init(traces_sample_rate=1.0)
    
    def original_with_defaults(name, count=10, flag=True):
        return f"{name}: {count}, {flag}"
    
    @sentry_sdk.tracing.trace
    def decorated_with_defaults(name, count=10, flag=True):
        return f"{name}: {count}, {flag}"
    
    # Test with partial arguments
    original_args = inspect.getcallargs(original_with_defaults, "test")
    decorated_args = inspect.getcallargs(decorated_with_defaults, "test")
    
    assert original_args == decorated_args, (
        f"Function with defaults signature changed. "
        f"Original: {original_args}, Decorated: {decorated_args}"
    )
    
    # Verify parameter names and defaults
    assert 'name' in decorated_args, "Parameter 'name' should be preserved"
    assert 'count' in decorated_args, "Parameter 'count' should be preserved"
    assert 'flag' in decorated_args, "Parameter 'flag' should be preserved"
    
    print("PASS: Function with defaults signature preserved")


def main():
    """Run all tests."""
    print("=" * 60)
    print("Testing trace decorator function signature preservation")
    print("=" * 60)
    
    tests = [
        test_sync_function_signature_preserved,
        test_async_function_signature_preserved,
        test_function_with_defaults_signature_preserved,
    ]
    
    failed = 0
    for test in tests:
        try:
            test()
        except AssertionError as e:
            print(f"FAIL: {test.__name__}")
            print(f"  Error: {e}")
            failed += 1
        except Exception as e:
            print(f"ERROR: {test.__name__}")
            print(f"  Exception: {e}")
            failed += 1
    
    print("=" * 60)
    if failed == 0:
        print("All tests passed!")
        return 0
    else:
        print(f"{failed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
