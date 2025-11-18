"""
Test Structure
Verify that all agents and imports are working without making API calls.
"""

import sys
from typing import Dict, Any


def test_imports():
    """Test that all agents can be imported."""
    print("Testing imports...")
    try:
        from agents import (
            BaseAgent,
            BlockStrategistAgent,
            WeekOrchestratorAgent,
            RunningCoach,
            StrengthCoach,
            StrengthEnduranceCoach,
            HyroxComboCoach,
            WeekAssembler,
            BlockValidatorAgent
        )
        print("✓ All agent imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False


def test_agent_initialization():
    """Test that all agents can be initialized."""
    print("\nTesting agent initialization...")
    try:
        from agents import (
            BlockStrategistAgent,
            WeekOrchestratorAgent,
            RunningCoach,
            StrengthCoach,
            StrengthEnduranceCoach,
            HyroxComboCoach,
            WeekAssembler,
            BlockValidatorAgent
        )

        # Initialize all agents
        block_strategist = BlockStrategistAgent()
        print("✓ BlockStrategistAgent initialized")

        week_orchestrator = WeekOrchestratorAgent()
        print("✓ WeekOrchestratorAgent initialized")

        running_coach = RunningCoach()
        print("✓ RunningCoach initialized")

        strength_coach = StrengthCoach()
        print("✓ StrengthCoach initialized")

        strength_endurance_coach = StrengthEnduranceCoach()
        print("✓ StrengthEnduranceCoach initialized")

        hyrox_combo_coach = HyroxComboCoach()
        print("✓ HyroxComboCoach initialized")

        week_assembler = WeekAssembler()
        print("✓ WeekAssembler initialized")

        block_validator = BlockValidatorAgent()
        print("✓ BlockValidatorAgent initialized")

        return True
    except Exception as e:
        print(f"✗ Initialization failed: {e}")
        return False


def test_builder_initialization():
    """Test that the main builder can be initialized."""
    print("\nTesting TrainingBlockBuilder initialization...")
    try:
        from create_training_block import TrainingBlockBuilder

        builder = TrainingBlockBuilder()
        print("✓ TrainingBlockBuilder initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Builder initialization failed: {e}")
        return False


def test_week_assembler_functionality():
    """Test the non-LLM WeekAssembler with mock data."""
    print("\nTesting WeekAssembler functionality...")
    try:
        from agents import WeekAssembler

        assembler = WeekAssembler()

        # Mock data
        week_strategy = {
            "weekNumber": 1,
            "weekObjective": "Test objective",
            "focusAreas": ["running", "strength"],
            "volumeGuidance": "moderate",
            "intensityGuidance": "moderate"
        }

        week_schedule = {
            "weekNumber": 1,
            "sessionSchedule": [],
            "weeklyIntensityDistribution": {
                "lowIntensitySessions": 3,
                "moderateIntensitySessions": 1,
                "highIntensitySessions": 1,
                "totalSessions": 5
            }
        }

        designed_sessions = [
            {
                "dayOfWeek": "tuesday",
                "sessionType": "runningEndurance",
                "sessionGoal": "Build aerobic base",
                "workout": {
                    "name": "Zone 2 Base Run",
                    "sessionType": "runningEndurance",
                    "totalDuration": "60 minutes"
                }
            },
            {
                "dayOfWeek": "thursday",
                "sessionType": "strengthMaximal",
                "sessionGoal": "Build maximal strength",
                "workout": {
                    "name": "Heavy Squat Day",
                    "sessionType": "strengthMaximal",
                    "totalDuration": "75 minutes"
                }
            }
        ]

        # Test assembly
        assembled_week = assembler.assemble_week(
            week_strategy=week_strategy,
            week_schedule=week_schedule,
            designed_sessions=designed_sessions
        )

        # Verify structure
        assert assembled_week['weekNumber'] == 1
        assert len(assembled_week['sessions']) == 2
        assert assembled_week['weekMetrics']['totalSessions'] == 2

        print("✓ WeekAssembler functionality verified")
        return True
    except Exception as e:
        print(f"✗ WeekAssembler test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_file_structure():
    """Test that all expected files exist."""
    print("\nTesting file structure...")
    import os

    required_files = [
        "agents/__init__.py",
        "agents/base_agent.py",
        "agents/block_strategist.py",
        "agents/week_orchestrator.py",
        "agents/running_coach.py",
        "agents/strength_coach.py",
        "agents/strength_endurance_coach.py",
        "agents/hyrox_combo_coach.py",
        "agents/week_assembler.py",
        "agents/block_validator.py",
        "create_training_block.py",
        "requirements.txt",
        "README.md",
        "GETTING_STARTED.md",
        "IMPLEMENTATION_SUMMARY.md"
    ]

    all_exist = True
    for filepath in required_files:
        if os.path.exists(filepath):
            print(f"✓ {filepath}")
        else:
            print(f"✗ {filepath} - MISSING")
            all_exist = False

    return all_exist


def main():
    """Run all tests."""
    print("=" * 80)
    print("TESTING HYROX TRAINING BLOCK BUILDER STRUCTURE")
    print("=" * 80)
    print()

    tests = [
        ("File Structure", test_file_structure),
        ("Imports", test_imports),
        ("Agent Initialization", test_agent_initialization),
        ("Builder Initialization", test_builder_initialization),
        ("WeekAssembler Functionality", test_week_assembler_functionality)
    ]

    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ {test_name} failed with exception: {e}")
            results.append((test_name, False))
        print()

    # Summary
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} - {test_name}")

    all_passed = all(result for _, result in results)
    print()
    if all_passed:
        print("✓ All tests passed! Structure is ready.")
        print("\nNext steps:")
        print("1. Set ANTHROPIC_API_KEY environment variable")
        print("2. Run: python create_training_block.py")
        return 0
    else:
        print("✗ Some tests failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
