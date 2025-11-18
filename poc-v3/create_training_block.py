"""
Hyrox Training Block Builder
Main orchestrator for the goal-driven multi-agent system.
"""

import os
import json
from datetime import datetime
from typing import Dict, Any, List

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


class TrainingBlockBuilder:
    """
    Main orchestrator that coordinates all agents to build a complete training block.
    """

    def __init__(self):
        """Initialize all agents."""
        print("Initializing Hyrox Training Block Builder...")

        # Strategic planning
        self.block_strategist = BlockStrategistAgent()
        self.week_orchestrator = WeekOrchestratorAgent()

        # Specialist coaches
        self.running_coach = RunningCoach()
        self.strength_coach = StrengthCoach()
        self.strength_endurance_coach = StrengthEnduranceCoach()
        self.hyrox_combo_coach = HyroxComboCoach()

        # Data organization and validation
        self.week_assembler = WeekAssembler()
        self.block_validator = BlockValidatorAgent()

        print("All agents initialized.\n")

    def create_block(self, user_input: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a complete training block.

        Args:
            user_input: Complete user input with athlete data and constraints

        Returns:
            Complete training block with all weeks and validation
        """
        print("=" * 80)
        print("STARTING TRAINING BLOCK CREATION")
        print("=" * 80)
        print()

        # Step 1: Create block strategy
        print("STEP 1: Creating block strategy...")
        print("-" * 80)
        block_strategy = self.block_strategist.create_strategy(user_input)
        print()

        # Step 2: Create weekly plans
        print("STEP 2: Creating weekly plans...")
        print("-" * 80)
        weekly_plans = []
        previous_week = None

        for week_framework in block_strategy['weeklyFramework']:
            week_plan = self._create_week_plan(
                week_framework,
                user_input,
                previous_week
            )
            weekly_plans.append(week_plan)
            previous_week = week_plan
            print()

        # Step 3: Assemble complete block
        print("STEP 3: Assembling complete training block...")
        print("-" * 80)
        training_block = {
            "metadata": {
                "createdAt": datetime.utcnow().isoformat() + "Z",
                "version": "v3-goal-driven",
                "totalWeeks": len(weekly_plans)
            },
            "blockStrategy": block_strategy,
            "weeklyPlans": weekly_plans
        }
        print(f"Block assembled: {len(weekly_plans)} weeks")
        print()

        # Step 4: Validate block
        print("STEP 4: Validating training block...")
        print("-" * 80)
        validation = self.block_validator.validate_block(
            training_block,
            user_input['athleteData']
        )
        training_block['validation'] = validation
        print(f"Validation status: {validation['validationStatus']}")
        print()

        # Step 5: Save to file
        print("STEP 5: Saving training block...")
        print("-" * 80)
        output_path = self._save_block(training_block, user_input)
        print(f"Saved to: {output_path}")
        print()

        print("=" * 80)
        print("TRAINING BLOCK CREATION COMPLETE")
        print("=" * 80)
        print()
        print(f"Status: {validation['validationStatus']}")
        print(f"Total Weeks: {len(weekly_plans)}")
        print(f"Output File: {output_path}")
        print()

        # Print recommendations if any
        if validation.get('recommendations'):
            print("RECOMMENDATIONS:")
            for i, rec in enumerate(validation['recommendations'], 1):
                print(f"  {i}. {rec}")
            print()

        return training_block

    def _create_week_plan(
        self,
        week_framework: Dict[str, Any],
        user_input: Dict[str, Any],
        previous_week: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Create a complete plan for one week.

        Args:
            week_framework: Week strategy from BlockStrategist
            user_input: Original user input
            previous_week: Previous week's plan for progressive context

        Returns:
            Complete week plan with all designed sessions
        """
        week_num = week_framework['weekNumber']
        print(f"Creating Week {week_num}...")

        # Create training context from user input
        training_context = {
            'availableDays': user_input['availableDays'],
            'preferredRestDays': user_input['preferredRestDays'],
            'sessionsPerWeek': user_input['sessionsPerWeek']
        }

        # Step 1: Create session schedule
        week_schedule = self.week_orchestrator.create_week_schedule(
            week_strategy=week_framework,
            athlete_data=user_input['athleteData'],
            training_context=training_context,
            previous_week=previous_week
        )

        # Step 2: Design all sessions (route to specialist coaches)
        designed_sessions = []
        for session_assignment in week_schedule['sessionSchedule']:
            workout = self._route_to_coach(
                session_assignment,
                user_input['athleteData'],
                week_framework
            )

            # Combine session assignment with designed workout
            complete_session = {
                "dayOfWeek": session_assignment['dayOfWeek'],
                "sessionType": session_assignment['sessionType'],
                "sessionGoal": session_assignment['sessionGoal'],
                "intensityLevel": session_assignment['intensityLevel'],
                "workout": workout
            }
            designed_sessions.append(complete_session)

        # Step 3: Assemble week
        week_plan = self.week_assembler.assemble_week(
            week_strategy=week_framework,
            week_schedule=week_schedule,
            designed_sessions=designed_sessions
        )

        return week_plan

    def _route_to_coach(
        self,
        session_assignment: Dict[str, Any],
        athlete_data: Dict[str, Any],
        week_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Route a session assignment to the appropriate specialist coach.

        Args:
            session_assignment: Session info from WeekOrchestrator
            athlete_data: Athlete profile
            week_context: Week strategy and context

        Returns:
            Designed workout from specialist coach
        """
        session_type = session_assignment['sessionType']
        assigned_coach = session_assignment.get('assignedCoach', '')

        # Route based on session type or assigned coach
        if session_type in ['runningEndurance', 'runningQuality'] or 'Running' in assigned_coach:
            return self.running_coach.design_workout(session_assignment, athlete_data, week_context)

        elif session_type in ['strengthMaximal', 'strengthExplosive'] or 'Strength' in assigned_coach and 'Endurance' not in assigned_coach:
            return self.strength_coach.design_workout(session_assignment, athlete_data, week_context)

        elif session_type == 'strengthEndurance' or 'StrengthEndurance' in assigned_coach:
            return self.strength_endurance_coach.design_workout(session_assignment, athlete_data, week_context)

        elif session_type == 'hyroxCombo' or 'Combo' in assigned_coach:
            return self.hyrox_combo_coach.design_workout(session_assignment, athlete_data, week_context)

        elif session_type == 'recovery':
            # Simple recovery session (no coach needed)
            return {
                "name": "Recovery Day",
                "sessionType": "recovery",
                "totalDuration": "30-45 minutes",
                "activities": [
                    "Easy walk or bike (20-30 min, Zone 1)",
                    "Mobility work (10-15 min)",
                    "Optional: yoga, stretching, or foam rolling"
                ],
                "coachingCues": [
                    "Keep intensity very low - you should feel better after, not tired",
                    "Focus on movement quality and relaxation",
                    "This is active recovery, not a workout"
                ]
            }

        else:
            raise ValueError(f"Unknown session type: {session_type}")

    def _save_block(self, training_block: Dict[str, Any], user_input: Dict[str, Any]) -> str:
        """
        Save training block to JSON file.

        Args:
            training_block: Complete training block
            user_input: Original user input

        Returns:
            Path to saved file
        """
        # Create output directory if needed
        output_dir = "poc-v3/output"
        os.makedirs(output_dir, exist_ok=True)

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        weeks = training_block['metadata']['totalWeeks']
        filename = f"training_block_{weeks}weeks_{timestamp}.json"
        filepath = os.path.join(output_dir, filename)

        # Save to file
        with open(filepath, 'w') as f:
            json.dump(training_block, f, indent=2)

        return filepath


def main():
    """
    Example usage of the Training Block Builder.
    """
    # Example athlete data
    user_input = {
        "athleteData": {
            "age": 41,
            "fitnessLevel": "intermediate",
            "hrMax": 188,
            "zone2HR": {"low": 113, "high": 131},
            "thresholdPaces": {
                "T1": "4:37/km",  # Lactate threshold
                "T2": "4:17/km"   # Critical velocity
            },
            "estimatedMaxes": {
                "backSquat": "140kg",
                "deadlift": "160kg",
                "benchPress": "100kg"
            },
            "equipment": [
                "barbell",
                "dumbbells",
                "skierg",
                "rower",
                "sleds",
                "wall_balls",
                "sandbag"
            ]
        },
        "raceDate": "2026-05-15",
        "blockGoal": "Build aerobic base and Hyrox station proficiency for spring race",
        "weeksInBlock": 6,
        "trainingDaysPerWeek": 5,
        "sessionsPerWeek": 5,
        "availableDays": ["tuesday", "wednesday", "thursday", "saturday", "sunday"],
        "preferredRestDays": ["monday", "friday"]
    }

    # Check for API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ERROR: ANTHROPIC_API_KEY environment variable not set")
        print("Please set it with: export ANTHROPIC_API_KEY='your-key-here'")
        return

    # Create training block
    builder = TrainingBlockBuilder()
    training_block = builder.create_block(user_input)

    print("Done! Review the output file for your complete training block.")


if __name__ == "__main__":
    main()
