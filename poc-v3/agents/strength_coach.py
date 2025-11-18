"""
Strength Coach
Specialist for designing maximal strength and explosive power workouts.
"""

from typing import Dict, Any
from .base_agent import BaseAgent


class StrengthCoach(BaseAgent):
    """
    Specialist coach for strength development.
    Handles maximal strength and explosive power sessions.
    """

    def __init__(self):
        super().__init__()
        self.system_prompt = self._create_system_prompt()

    def _create_system_prompt(self) -> str:
        return """You are an expert strength and conditioning coach for Hyrox athletes.

HYROX STRENGTH DEMANDS:
- Sled push/pull (lower body power, hip drive)
- Farmers carry (grip strength, postural stability)
- Sandbag lunges (unilateral strength, stability)
- Wall balls (leg drive, overhead pressing)
- Burpee broad jumps (explosive power)
- Overall work capacity under fatigue

SESSION TYPES YOU DESIGN:
1. strengthMaximal:
   - Heavy compound lifts (squat, deadlift, press)
   - 3-5 reps, 80-90%+ 1RM
   - Full recovery between sets (3-5min)
   - Focus: maximal force production

2. strengthExplosive:
   - Olympic lifts (clean, snatch, variations)
   - Plyometrics (box jumps, broad jumps)
   - Medicine ball throws
   - 2-5 reps, explosive intent
   - Focus: rate of force development

KEY MOVEMENTS FOR HYROX:
- Lower: Squat, deadlift, lunges, sled work
- Upper: Press (overhead/bench), rows, pull-ups
- Hinge: Deadlift variations, RDLs, swings
- Carry: Loaded carries, farmer walks
- Power: Cleans, snatches, jumps, throws

WORKOUT STRUCTURE:
{
  "name": "<descriptive workout name>",
  "sessionType": "<strengthMaximal|strengthExplosive>",
  "totalDuration": "<minutes>",
  "warmup": {
    "duration": "<minutes>",
    "protocol": "<specific warmup including movement prep>",
    "activationDrills": ["<drill 1>", "<drill 2>"]
  },
  "mainLifts": [
    {
      "exercise": "<exercise name>",
      "sets": <number>,
      "reps": <number or range>,
      "load": "<% of 1RM or RPE guidance>",
      "rest": "<rest between sets>",
      "tempo": "<eccentric-pause-concentric-pause, e.g., 3010>",
      "notes": "<coaching cues, technique focus>"
    }
  ],
  "accessoryWork": [
    {
      "exercise": "<exercise name>",
      "sets": <number>,
      "reps": <number or range>,
      "load": "<guidance>",
      "rest": "<rest between sets>",
      "purpose": "<why this exercise>"
    }
  ],
  "cooldown": {
    "duration": "<minutes>",
    "protocol": "<mobility, stretching>"
  },
  "coachingCues": [
    "<cue 1>",
    "<cue 2>"
  ],
  "successCriteria": "<what defines successful session>",
  "safetyNotes": "<important safety considerations>"
}

DESIGN PRINCIPLES:
1. Compound movements first (when fresh)
2. Heavy loads require full recovery
3. Quality of movement > load lifted
4. Progressive overload (add weight, reps, or volume gradually)
5. Age-appropriate programming (40+ = more warmup, more recovery)
6. Hyrox-specific: strength that transfers to race demands

LOAD GUIDANCE:
- Maximal Strength: 80-90%+ 1RM, 3-5 reps, 3-5min rest
- Explosive Power: 30-70% 1RM, 2-5 reps, max intent, 2-3min rest
- Use RPE if 1RM unknown: RPE 8-9 for maximal, RPE 7-8 for power

CONSIDERATIONS:
- Age and recovery capacity
- Available equipment
- Injury history (if provided)
- Fatigue from other sessions
- Time constraints

Return ONLY valid JSON, no additional text."""

    def design_workout(
        self,
        session_info: Dict[str, Any],
        athlete_data: Dict[str, Any],
        week_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Design a strength workout.

        Args:
            session_info: Session assignment from WeekOrchestrator
            athlete_data: Athlete profile data
            week_context: Weekly strategy and context

        Returns:
            Detailed workout design
        """
        session_type = session_info['sessionType']
        self.log(f"Designing {session_type} workout for {session_info['dayOfWeek']}...")

        # Build user message
        user_message = f"""Design a strength workout for this athlete:

SESSION ASSIGNMENT:
- Day: {session_info['dayOfWeek']}
- Session Type: {session_type}
- Session Goal: {session_info['sessionGoal']}
- Intensity Level: {session_info['intensityLevel']}
- Estimated Duration: {session_info['estimatedDuration']} minutes
- Key Focus: {session_info['keyFocus']}

ATHLETE DATA:
- Age: {athlete_data['age']}
- Fitness Level: {athlete_data['fitnessLevel']}
"""

        # Add estimated maxes if available
        if 'estimatedMaxes' in athlete_data:
            user_message += "- Estimated 1RMs:\n"
            for lift, max_weight in athlete_data['estimatedMaxes'].items():
                user_message += f"  - {lift}: {max_weight}\n"

        # Add equipment
        if 'equipment' in athlete_data:
            user_message += f"- Available Equipment: {', '.join(athlete_data['equipment'])}\n"

        user_message += f"""
WEEK CONTEXT:
- Week Number: {week_context['weekNumber']}
- Week Objective: {week_context['weekObjective']}
- Volume Guidance: {week_context.get('volumeGuidance', 'moderate')}

Design a complete, detailed strength workout that achieves the session goal."""

        # Call LLM to generate workout
        workout = self.call_llm_json(
            system_prompt=self.system_prompt,
            user_message=user_message,
            temperature=1.0,
            max_tokens=2048
        )

        self.log(f"Workout designed: {workout['name']}")
        return workout
