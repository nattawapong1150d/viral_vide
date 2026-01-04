#!/usr/bin/env python
"""Test script for Phase 1 features."""

import sys
import traceback

def test_imports():
    """Test all Phase 1 module imports."""
    print("="*60)
    print("TEST 1: Module Imports")
    print("="*60)

    modules = [
        "viral_video_machine.core.feature_flags",
        "viral_video_machine.core.circuit_breaker",
        "viral_video_machine.core.idempotency",
        "viral_video_machine.core.error_taxonomy",
    ]

    for module in modules:
        try:
            __import__(module)
            print(f"✓ {module}")
        except Exception as e:
            print(f"✗ {module}: {e}")
            traceback.print_exc()
            return False

    print("\nAll imports successful!\n")
    return True


def test_feature_flags():
    """Test Feature Flags System."""
    print("="*60)
    print("TEST 2: Feature Flags System")
    print("="*60)

    try:
        from viral_video_machine.core.feature_flags import (
            get_feature_flag_manager,
            FeatureFlag,
            is_feature_enabled
        )

        manager = get_feature_flag_manager()

        # Test 1: Get all flags
        flags = manager.get_all_flags()
        print(f"✓ Total flags: {len(flags)}")

        # Test 2: Check if enabled
        enabled = is_feature_enabled(FeatureFlag.TREND_MONITORING, user_type="free")
        print(f"✓ TREND_MONITORING enabled for free user: {enabled}")

        # Test 3: Check pro-only feature
        enabled_pro = is_feature_enabled(FeatureFlag.RAPID_RESPONSE, user_type="pro")
        print(f"✓ RAPID_RESPONSE enabled for pro user: {enabled_pro}")

        # Test 4: Enable/disable
        manager.enable(FeatureFlag.RAPID_RESPONSE)
        print("✓ Enabled RAPID_RESPONSE")

        manager.disable(FeatureFlag.RAPID_RESPONSE)
        print("✓ Disabled RAPID_RESPONSE")

        print("\nFeature Flags tests passed!\n")
        return True

    except Exception as e:
        print(f"✗ Feature Flags test failed: {e}")
        traceback.print_exc()
        return False


def test_circuit_breaker():
    """Test Circuit Breaker."""
    print("="*60)
    print("TEST 3: Circuit Breaker")
    print("="*60)

    try:
        from viral_video_machine.core.circuit_breaker import (
            CircuitBreaker,
            CircuitBreakerError,
            TrendSpikeDetector,
            get_trend_spike_detector
        )

        # Test 1: Create circuit breaker
        breaker = CircuitBreaker("test_service", failure_threshold=3)
        print(f"✓ Created circuit breaker: {breaker.name}")

        # Test 2: Successful call
        def success_func():
            return "success"

        result = breaker.call(success_func)
        print(f"✓ Successful call: {result}")

        # Test 3: Failed call
        def fail_func():
            raise ValueError("Test error")

        try:
            breaker.call(fail_func)
        except ValueError:
            print("✓ Caught expected error")

        # Test 4: Trend spike detector
        detector = get_trend_spike_detector()
        is_false, reason = detector.is_false_positive("Test Topic", 1000, "google")
        print(f"✓ Trend spike detection: {reason}")

        print("\nCircuit Breaker tests passed!\n")
        return True

    except Exception as e:
        print(f"✗ Circuit Breaker test failed: {e}")
        traceback.print_exc()
        return False


def test_idempotency():
    """Test Idempotency System."""
    print("="*60)
    print("TEST 4: Idempotency System")
    print("="*60)

    try:
        from viral_video_machine.core.idempotency import (
            get_idempotency_store,
            IdempotencyKeyGenerator
        )

        store = get_idempotency_store()

        # Test 1: Generate key
        key = IdempotencyKeyGenerator.generate_key(
            endpoint="/test",
            user_id=1,
            request_data={"topic": "test"}
        )
        print(f"✓ Generated key: {key[:16]}...")

        # Test 2: Store and retrieve
        store.set(key, {"result": "success"}, "/test")
        record = store.get(key)
        print(f"✓ Stored and retrieved: {record.response}")

        # Test 3: Same input = same key
        key2 = IdempotencyKeyGenerator.generate_key(
            endpoint="/test",
            user_id=1,
            request_data={"topic": "test"}
        )
        assert key == key2, "Keys should be identical"
        print("✓ Deterministic key generation")

        print("\nIdempotency tests passed!\n")
        return True

    except Exception as e:
        print(f"✗ Idempotency test failed: {e}")
        traceback.print_exc()
        return False


def test_error_taxonomy():
    """Test Error Taxonomy."""
    print("="*60)
    print("TEST 5: Error Taxonomy")
    print("="*60)

    try:
        from viral_video_machine.core.error_taxonomy import (
            ClassifiedError,
            ErrorCategory,
            ErrorSeverity,
            ErrorAction,
            DataError,
            ModelError,
            InfrastructureError,
            get_error_logger,
            classify_and_log_error
        )

        # Test 1: Create classified error
        error = DataError("Test data error", context={"field": "topic"})
        print(f"✓ Created DataError: {error.category.value}")

        # Test 2: Error to dict
        error_dict = error.to_dict()
        print(f"✓ Error dict keys: {list(error_dict.keys())}")

        # Test 3: Log error
        logger = get_error_logger()
        logger.log_error(error)
        print("✓ Logged error")

        # Test 4: Auto-classify
        try:
            raise ConnectionError("Database connection failed")
        except Exception as e:
            classified = classify_and_log_error(e)
            print(f"✓ Auto-classified as: {classified.category.value}")

        # Test 5: Get stats
        stats = logger.get_error_stats()
        print(f"✓ Error stats: {stats['total_errors']} total errors")

        print("\nError Taxonomy tests passed!\n")
        return True

    except Exception as e:
        print(f"✗ Error Taxonomy test failed: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("PHASE 1 FEATURE TESTS")
    print("="*60 + "\n")

    tests = [
        ("Imports", test_imports),
        ("Feature Flags", test_feature_flags),
        ("Circuit Breaker", test_circuit_breaker),
        ("Idempotency", test_idempotency),
        ("Error Taxonomy", test_error_taxonomy),
    ]

    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except Exception as e:
            print(f"\n✗ {name} crashed: {e}\n")
            traceback.print_exc()
            results.append((name, False))

    # Summary
    print("="*60)
    print("TEST SUMMARY")
    print("="*60)

    for name, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status}: {name}")

    total = len(results)
    passed = sum(1 for _, s in results if s)

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 ALL TESTS PASSED! 🎉\n")
        return 0
    else:
        print(f"\n❌ {total - passed} tests failed\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
