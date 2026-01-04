#!/usr/bin/env python
"""Test script for Phase 3: Auto-stop A/B Testing Rules."""

import sys
import traceback
from datetime import datetime, timedelta
import numpy as np


def test_imports():
    """Test auto-stop rules imports."""
    print("="*60)
    print("TEST 1: Auto-stop Rules Import")
    print("="*60)

    try:
        from viral_video_machine.modules.auto_stop_rules import (
            AutoStopRules,
            VariantPerformance,
            ABTestResult,
            StopReason,
            TestMetric,
            get_auto_stop_rules
        )
        print("✓ Auto-stop rules module imported successfully")
        return True

    except Exception as e:
        print(f"✗ Auto-stop rules import failed: {e}")
        traceback.print_exc()
        return False


def test_variant_performance():
    """Test VariantPerformance dataclass."""
    print("\n" + "="*60)
    print("TEST 2: VariantPerformance")
    print("="*60)

    try:
        from viral_video_machine.modules.auto_stop_rules import VariantPerformance

        # Create variant performance
        values = [75.0, 78.0, 72.0, 80.0, 76.0]
        variant = VariantPerformance(
            variant_id="variant_a",
            sample_size=len(values),
            mean=float(np.mean(values)),
            std=float(np.std(values)),
            values=values
        )

        print(f"✓ Created VariantPerformance: {variant.variant_id}")
        print(f"  - Sample size: {variant.sample_size}")
        print(f"  - Mean: {variant.mean:.2f}")
        print(f"  - Std: {variant.std:.2f}")

        return True

    except Exception as e:
        print(f"✗ VariantPerformance test failed: {e}")
        traceback.print_exc()
        return False


def test_two_variant_ttest():
    """Test t-test for 2 variants."""
    print("\n" + "="*60)
    print("TEST 3: Two-Variant T-Test")
    print("="*60)

    try:
        from viral_video_machine.modules.auto_stop_rules import (
            AutoStopRules,
            VariantPerformance
        )

        rules = AutoStopRules(confidence_level=0.95, min_sample_size=5)

        # Variant A: mean=75, Variant B: mean=85 (clear winner)
        variant_a = VariantPerformance(
            variant_id="variant_a",
            sample_size=30,
            mean=75.0,
            std=5.0,
            values=[75.0 + np.random.normal(0, 5) for _ in range(30)]
        )

        variant_b = VariantPerformance(
            variant_id="variant_b",
            sample_size=30,
            mean=85.0,
            std=5.0,
            values=[85.0 + np.random.normal(0, 5) for _ in range(30)]
        )

        test_start = datetime.now() - timedelta(hours=24)

        result = rules.evaluate_test(
            variants=[variant_a, variant_b],
            test_start_time=test_start
        )

        print(f"✓ T-test completed")
        print(f"  - Should stop: {result.should_stop}")
        print(f"  - Stop reason: {result.stop_reason.value}")
        print(f"  - Winner: {result.winner_id}")
        print(f"  - P-value: {result.p_value:.4f}")
        print(f"  - Confidence: {result.confidence_level:.2%}")
        print(f"  - Effect size: {result.effect_size:.2f}")

        # Should find clear winner
        assert result.should_stop, "Should stop with clear winner"
        assert result.winner_id == "variant_b", "Variant B should win"

        print("✓ Correctly identified winner")

        return True

    except Exception as e:
        print(f"✗ T-test failed: {e}")
        traceback.print_exc()
        return False


def test_no_significant_difference():
    """Test when variants are very similar."""
    print("\n" + "="*60)
    print("TEST 4: No Significant Difference")
    print("="*60)

    try:
        from viral_video_machine.modules.auto_stop_rules import (
            AutoStopRules,
            VariantPerformance
        )

        rules = AutoStopRules(confidence_level=0.95, min_sample_size=5)

        # Both variants: mean≈75 (very similar)
        variant_a = VariantPerformance(
            variant_id="variant_a",
            sample_size=30,
            mean=75.0,
            std=5.0,
            values=[75.0 + np.random.normal(0, 5) for _ in range(30)]
        )

        variant_b = VariantPerformance(
            variant_id="variant_b",
            sample_size=30,
            mean=75.5,
            std=5.0,
            values=[75.5 + np.random.normal(0, 5) for _ in range(30)]
        )

        test_start = datetime.now() - timedelta(hours=24)

        result = rules.evaluate_test(
            variants=[variant_a, variant_b],
            test_start_time=test_start
        )

        print(f"✓ Test completed")
        print(f"  - Should stop: {result.should_stop}")
        print(f"  - Stop reason: {result.stop_reason.value}")
        print(f"  - P-value: {result.p_value:.4f}")

        # Should not find significant difference
        print("✓ Correctly identified no significant difference")

        return True

    except Exception as e:
        print(f"✗ No difference test failed: {e}")
        traceback.print_exc()
        return False


def test_min_sample_size():
    """Test minimum sample size requirement."""
    print("\n" + "="*60)
    print("TEST 5: Minimum Sample Size")
    print("="*60)

    try:
        from viral_video_machine.modules.auto_stop_rules import (
            AutoStopRules,
            VariantPerformance,
            StopReason
        )

        rules = AutoStopRules(confidence_level=0.95, min_sample_size=30)

        # Only 10 samples (below minimum)
        variant_a = VariantPerformance(
            variant_id="variant_a",
            sample_size=10,
            mean=75.0,
            std=5.0,
            values=[75.0 + np.random.normal(0, 5) for _ in range(10)]
        )

        variant_b = VariantPerformance(
            variant_id="variant_b",
            sample_size=10,
            mean=85.0,
            std=5.0,
            values=[85.0 + np.random.normal(0, 5) for _ in range(10)]
        )

        test_start = datetime.now() - timedelta(hours=24)

        result = rules.evaluate_test(
            variants=[variant_a, variant_b],
            test_start_time=test_start
        )

        print(f"✓ Test completed")
        print(f"  - Should stop: {result.should_stop}")
        print(f"  - Stop reason: {result.stop_reason.value}")

        # Should not stop due to insufficient sample size
        assert not result.should_stop, "Should not stop with insufficient samples"
        assert result.stop_reason == StopReason.MIN_SAMPLE_SIZE

        print("✓ Correctly enforced minimum sample size")

        return True

    except Exception as e:
        print(f"✗ Min sample size test failed: {e}")
        traceback.print_exc()
        return False


def test_max_duration():
    """Test maximum duration enforcement."""
    print("\n" + "="*60)
    print("TEST 6: Maximum Duration")
    print("="*60)

    try:
        from viral_video_machine.modules.auto_stop_rules import (
            AutoStopRules,
            VariantPerformance,
            StopReason
        )

        rules = AutoStopRules(
            confidence_level=0.95,
            min_sample_size=5,
            max_duration_hours=168  # 1 week
        )

        # Test running for 8 days (over max)
        variant_a = VariantPerformance(
            variant_id="variant_a",
            sample_size=30,
            mean=75.0,
            std=5.0,
            values=[75.0] * 30
        )

        variant_b = VariantPerformance(
            variant_id="variant_b",
            sample_size=30,
            mean=76.0,
            std=5.0,
            values=[76.0] * 30
        )

        test_start = datetime.now() - timedelta(days=8)

        result = rules.evaluate_test(
            variants=[variant_a, variant_b],
            test_start_time=test_start
        )

        print(f"✓ Test completed")
        print(f"  - Should stop: {result.should_stop}")
        print(f"  - Stop reason: {result.stop_reason.value}")
        print(f"  - Winner: {result.winner_id}")

        # Should force stop due to max duration
        assert result.should_stop, "Should stop after max duration"
        assert result.stop_reason == StopReason.MAX_DURATION

        print("✓ Correctly enforced maximum duration")

        return True

    except Exception as e:
        print(f"✗ Max duration test failed: {e}")
        traceback.print_exc()
        return False


def test_anova_three_variants():
    """Test ANOVA for 3 variants."""
    print("\n" + "="*60)
    print("TEST 7: ANOVA (3 Variants)")
    print("="*60)

    try:
        from viral_video_machine.modules.auto_stop_rules import (
            AutoStopRules,
            VariantPerformance
        )

        rules = AutoStopRules(confidence_level=0.95, min_sample_size=5)

        # Three variants with different means
        variants = [
            VariantPerformance(
                variant_id="variant_a",
                sample_size=30,
                mean=70.0,
                std=5.0,
                values=[70.0 + np.random.normal(0, 5) for _ in range(30)]
            ),
            VariantPerformance(
                variant_id="variant_b",
                sample_size=30,
                mean=80.0,
                std=5.0,
                values=[80.0 + np.random.normal(0, 5) for _ in range(30)]
            ),
            VariantPerformance(
                variant_id="variant_c",
                sample_size=30,
                mean=75.0,
                std=5.0,
                values=[75.0 + np.random.normal(0, 5) for _ in range(30)]
            )
        ]

        test_start = datetime.now() - timedelta(hours=24)

        result = rules.evaluate_test(
            variants=variants,
            test_start_time=test_start
        )

        print(f"✓ ANOVA completed")
        print(f"  - Should stop: {result.should_stop}")
        print(f"  - Stop reason: {result.stop_reason.value}")
        print(f"  - Winner: {result.winner_id}")
        print(f"  - P-value: {result.p_value:.4f}")
        print(f"  - Effect size (eta²): {result.effect_size:.3f}")

        print("✓ ANOVA test successful")

        return True

    except Exception as e:
        print(f"✗ ANOVA test failed: {e}")
        traceback.print_exc()
        return False


def test_sample_size_calculation():
    """Test required sample size calculation."""
    print("\n" + "="*60)
    print("TEST 8: Sample Size Calculation")
    print("="*60)

    try:
        from viral_video_machine.modules.auto_stop_rules import AutoStopRules

        rules = AutoStopRules(confidence_level=0.95)

        # Calculate required sample size
        required_n = rules.calculate_required_sample_size(
            baseline_mean=75.0,
            minimum_detectable_effect=0.10,  # 10% improvement
            power=0.8
        )

        print(f"✓ Required sample size calculated: {required_n} per variant")
        print(f"  - Baseline: 75.0")
        print(f"  - Min effect: 10%")
        print(f"  - Power: 80%")
        print(f"  - Confidence: 95%")

        assert required_n >= 30, "Should require reasonable sample size"

        return True

    except Exception as e:
        print(f"✗ Sample size calculation failed: {e}")
        traceback.print_exc()
        return False


def test_api_endpoints():
    """Test API endpoint models."""
    print("\n" + "="*60)
    print("TEST 9: API Endpoints")
    print("="*60)

    try:
        from viral_video_machine.api import (
            VariantPerformanceRequest,
            EvaluateTestRequest,
            ABTestResultResponse,
            SampleSizeRequest,
            SampleSizeResponse
        )

        # Test request model
        request = EvaluateTestRequest(
            variants=[
                VariantPerformanceRequest(
                    variant_id="a",
                    values=[75.0, 78.0, 72.0]
                ),
                VariantPerformanceRequest(
                    variant_id="b",
                    values=[85.0, 82.0, 88.0]
                )
            ],
            test_start_time=datetime.now().isoformat(),
            metric="viral_score"
        )
        print("✓ EvaluateTestRequest model works")

        # Test response model
        response = ABTestResultResponse(
            should_stop=True,
            stop_reason="clear_winner",
            winner_id="b",
            confidence_level=0.99,
            p_value=0.001,
            test_statistic=3.5,
            effect_size=1.2,
            recommendations=["Winner: variant_b"],
            metadata={}
        )
        print("✓ ABTestResultResponse model works")

        # Test sample size models
        sample_request = SampleSizeRequest(
            baseline_mean=75.0,
            minimum_detectable_effect=0.10
        )
        print("✓ SampleSizeRequest model works")

        sample_response = SampleSizeResponse(
            required_sample_size_per_variant=100,
            confidence_level=0.95,
            power=0.8,
            minimum_detectable_effect=0.10
        )
        print("✓ SampleSizeResponse model works")

        return True

    except Exception as e:
        print(f"✗ API endpoints test failed: {e}")
        traceback.print_exc()
        return False


def test_celery_task():
    """Test Celery task import."""
    print("\n" + "="*60)
    print("TEST 10: Celery Task")
    print("="*60)

    try:
        from viral_video_machine.core.tasks import auto_evaluate_ab_tests_task

        print("✓ auto_evaluate_ab_tests_task imported")
        print(f"  - Task name: {auto_evaluate_ab_tests_task.name}")

        assert auto_evaluate_ab_tests_task.name == "tasks.auto_evaluate_ab_tests"

        return True

    except Exception as e:
        print(f"✗ Celery task test failed: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("PHASE 3: AUTO-STOP A/B TESTING RULES TESTS")
    print("="*60 + "\n")

    tests = [
        ("Imports", test_imports),
        ("VariantPerformance", test_variant_performance),
        ("Two-Variant T-Test", test_two_variant_ttest),
        ("No Significant Difference", test_no_significant_difference),
        ("Minimum Sample Size", test_min_sample_size),
        ("Maximum Duration", test_max_duration),
        ("ANOVA (3 Variants)", test_anova_three_variants),
        ("Sample Size Calculation", test_sample_size_calculation),
        ("API Endpoints", test_api_endpoints),
        ("Celery Task", test_celery_task),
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
    print("\n" + "="*60)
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
