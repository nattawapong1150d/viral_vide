#!/usr/bin/env python
"""Test script for Phase 2: Prediction Feedback Loop."""

import sys
import traceback
from datetime import datetime


def test_feedback_loop_import():
    """Test feedback loop module import."""
    print("="*60)
    print("TEST 1: Feedback Loop Module Import")
    print("="*60)

    try:
        from viral_video_machine.modules.feedback_loop import (
            PerformanceRecord,
            PredictionFeedbackLoop,
            get_feedback_loop
        )
        print("✓ Feedback loop module imported successfully")
        return True

    except Exception as e:
        print(f"✗ Feedback loop import failed: {e}")
        traceback.print_exc()
        return False


def test_performance_record():
    """Test PerformanceRecord dataclass."""
    print("\n" + "="*60)
    print("TEST 2: PerformanceRecord")
    print("="*60)

    try:
        from viral_video_machine.modules.feedback_loop import PerformanceRecord

        # Create a performance record
        record = PerformanceRecord(
            pipeline_id=1,
            topic="Test Topic",
            predicted_score=75.0,
            actual_views=10000,
            actual_engagement=0.05,
            actual_viral_score=70.0,
            error=5.0,
            metadata={"strategy": "test"}
        )

        print(f"✓ Created PerformanceRecord: pipeline_id={record.pipeline_id}")
        print(f"  - Topic: {record.topic}")
        print(f"  - Predicted Score: {record.predicted_score}")
        print(f"  - Actual Viral Score: {record.actual_viral_score}")
        print(f"  - Error: {record.error}")

        return True

    except Exception as e:
        print(f"✗ PerformanceRecord test failed: {e}")
        traceback.print_exc()
        return False


def test_viral_score_calculation():
    """Test actual viral score calculation."""
    print("\n" + "="*60)
    print("TEST 3: Viral Score Calculation")
    print("="*60)

    try:
        from viral_video_machine.modules.feedback_loop import PredictionFeedbackLoop

        feedback_loop = PredictionFeedbackLoop()

        # Test with different scenarios
        test_cases = [
            (1000, 0.05, 10, 5, "Low performance"),
            (50000, 0.10, 100, 50, "Medium performance"),
            (500000, 0.20, 500, 200, "High performance"),
        ]

        for views, engagement, shares, comments, label in test_cases:
            score = feedback_loop._calculate_actual_viral_score(
                views=views,
                engagement_rate=engagement,
                shares=shares,
                comments=comments
            )
            print(f"✓ {label}: views={views}, engagement={engagement}, score={score:.2f}")

        return True

    except Exception as e:
        print(f"✗ Viral score calculation test failed: {e}")
        traceback.print_exc()
        return False


def test_feedback_loop_singleton():
    """Test feedback loop singleton."""
    print("\n" + "="*60)
    print("TEST 4: Feedback Loop Singleton")
    print("="*60)

    try:
        from viral_video_machine.modules.feedback_loop import get_feedback_loop

        # Get feedback loop instance twice
        loop1 = get_feedback_loop()
        loop2 = get_feedback_loop()

        # Should be the same instance
        assert loop1 is loop2, "Feedback loop should be a singleton"
        print("✓ Feedback loop is a singleton")

        # Check records list
        print(f"✓ Initial records count: {len(loop1.records)}")

        return True

    except Exception as e:
        print(f"✗ Feedback loop singleton test failed: {e}")
        traceback.print_exc()
        return False


def test_get_retraining_data():
    """Test retraining data preparation."""
    print("\n" + "="*60)
    print("TEST 5: Retraining Data Preparation")
    print("="*60)

    try:
        from viral_video_machine.modules.feedback_loop import (
            get_feedback_loop,
            PerformanceRecord
        )

        feedback_loop = get_feedback_loop()

        # Add some mock records
        for i in range(5):
            record = PerformanceRecord(
                pipeline_id=i,
                topic=f"Test Topic {i}",
                predicted_score=70.0 + i,
                actual_views=10000 * (i + 1),
                actual_engagement=0.05,
                actual_viral_score=65.0 + i,
                error=5.0,
                metadata={"strategy": "test", "trend_source": "google"}
            )
            feedback_loop.records.append(record)

        # Get retraining data (should fail - not enough samples)
        training_data = feedback_loop.get_retraining_data(min_samples=100)
        assert training_data is None, "Should return None with insufficient samples"
        print("✓ Correctly returns None for insufficient samples")

        # Get retraining data with lower threshold
        training_data = feedback_loop.get_retraining_data(min_samples=5)
        assert training_data is not None, "Should return data with sufficient samples"
        assert len(training_data) == 5, f"Expected 5 samples, got {len(training_data)}"
        print(f"✓ Prepared {len(training_data)} training samples")

        # Check data structure
        features, target = training_data[0]
        print(f"✓ Sample features keys: {list(features.keys())}")
        print(f"✓ Sample target: {target:.2f}")

        return True

    except Exception as e:
        print(f"✗ Retraining data test failed: {e}")
        traceback.print_exc()
        return False


def test_accuracy_calculation():
    """Test accuracy metrics calculation."""
    print("\n" + "="*60)
    print("TEST 6: Accuracy Metrics Calculation")
    print("="*60)

    try:
        from viral_video_machine.modules.feedback_loop import (
            get_feedback_loop,
            PerformanceRecord
        )

        feedback_loop = get_feedback_loop()

        # Clear existing records
        feedback_loop.records = []

        # Add records with known errors
        errors = [5.0, 8.0, 3.0, 12.0, 6.0]  # MAE = 6.8
        for i, error in enumerate(errors):
            record = PerformanceRecord(
                pipeline_id=i,
                topic=f"Test Topic {i}",
                predicted_score=70.0,
                actual_views=10000,
                actual_engagement=0.05,
                actual_viral_score=70.0 - error,
                error=error,
                metadata={"strategy": "emotion_heavy"}
            )
            feedback_loop.records.append(record)

        # Get accuracy metrics
        metrics = feedback_loop.get_prediction_accuracy(time_window_days=30)

        print(f"✓ Status: {metrics['status']}")
        print(f"✓ Total Records: {metrics['total_records']}")
        print(f"✓ MAE: {metrics['mae']:.2f}")
        print(f"✓ Accuracy Rate: {metrics['accuracy_rate']:.2%}")
        print(f"✓ Accurate Predictions: {metrics['accurate_predictions']}")
        print(f"✓ Best Strategy: {metrics['best_strategy']}")

        # Verify calculations
        expected_mae = sum(errors) / len(errors)
        assert abs(metrics['mae'] - expected_mae) < 0.01, f"MAE mismatch: {metrics['mae']} vs {expected_mae}"
        print("✓ MAE calculation verified")

        return True

    except Exception as e:
        print(f"✗ Accuracy calculation test failed: {e}")
        traceback.print_exc()
        return False


def test_api_endpoints():
    """Test feedback loop API endpoints."""
    print("\n" + "="*60)
    print("TEST 7: API Endpoints")
    print("="*60)

    try:
        from viral_video_machine.api import (
            RecordPerformanceRequest,
            RecordPerformanceResponse,
            PredictionAccuracyResponse,
            RetrainingResponse
        )

        # Test Pydantic models
        perf_request = RecordPerformanceRequest(
            actual_views=10000,
            actual_engagement_rate=0.05,
            actual_shares=50,
            actual_comments=20
        )
        print(f"✓ RecordPerformanceRequest model works")

        perf_response = RecordPerformanceResponse(
            pipeline_id=1,
            predicted_score=75.0,
            actual_viral_score=70.0,
            error=5.0,
            message="Test"
        )
        print(f"✓ RecordPerformanceResponse model works")

        accuracy_response = PredictionAccuracyResponse(
            status="success",
            time_window_days=30,
            total_records=10,
            mae=5.5,
            accuracy_rate=0.8,
            accurate_predictions=8,
            strategy_performance={"test": 5.0},
            best_strategy="test"
        )
        print(f"✓ PredictionAccuracyResponse model works")

        retrain_response = RetrainingResponse(
            status="success",
            samples_used=100,
            model_path="models/test.pkl",
            timestamp="2024-01-01T00:00:00"
        )
        print(f"✓ RetrainingResponse model works")

        return True

    except Exception as e:
        print(f"✗ API endpoints test failed: {e}")
        traceback.print_exc()
        return False


def test_celery_tasks():
    """Test feedback loop Celery tasks."""
    print("\n" + "="*60)
    print("TEST 8: Celery Tasks")
    print("="*60)

    try:
        from viral_video_machine.core.tasks import (
            check_and_retrain_model_task,
            collect_performance_metrics_task,
            record_pipeline_performance_task
        )

        print("✓ check_and_retrain_model_task imported")
        print("✓ collect_performance_metrics_task imported")
        print("✓ record_pipeline_performance_task imported")

        # Verify task names
        assert check_and_retrain_model_task.name == "tasks.check_and_retrain_model"
        assert collect_performance_metrics_task.name == "tasks.collect_performance_metrics"
        assert record_pipeline_performance_task.name == "tasks.record_pipeline_performance"
        print("✓ Task names verified")

        return True

    except Exception as e:
        print(f"✗ Celery tasks test failed: {e}")
        traceback.print_exc()
        return False


def test_celery_beat_schedule():
    """Test Celery Beat schedule configuration."""
    print("\n" + "="*60)
    print("TEST 9: Celery Beat Schedule")
    print("="*60)

    try:
        from viral_video_machine.celery_app import celery_app

        schedule = celery_app.conf.beat_schedule

        # Check if feedback loop tasks are scheduled
        assert 'collect-performance-metrics-daily' in schedule
        assert 'check-and-retrain-model-weekly' in schedule

        print("✓ collect-performance-metrics-daily scheduled")
        print(f"  Task: {schedule['collect-performance-metrics-daily']['task']}")

        print("✓ check-and-retrain-model-weekly scheduled")
        print(f"  Task: {schedule['check-and-retrain-model-weekly']['task']}")

        return True

    except Exception as e:
        print(f"✗ Celery Beat schedule test failed: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("PHASE 2: PREDICTION FEEDBACK LOOP TESTS")
    print("="*60 + "\n")

    tests = [
        ("Feedback Loop Import", test_feedback_loop_import),
        ("PerformanceRecord", test_performance_record),
        ("Viral Score Calculation", test_viral_score_calculation),
        ("Feedback Loop Singleton", test_feedback_loop_singleton),
        ("Retraining Data Preparation", test_get_retraining_data),
        ("Accuracy Calculation", test_accuracy_calculation),
        ("API Endpoints", test_api_endpoints),
        ("Celery Tasks", test_celery_tasks),
        ("Celery Beat Schedule", test_celery_beat_schedule),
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
