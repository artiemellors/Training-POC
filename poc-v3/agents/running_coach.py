"""
Running Coach
Specialist for designing running workouts (endurance and quality sessions).
"""

from typing import Dict, Any
from .base_agent import BaseAgent


class RunningCoach(BaseAgent):
    """
    Specialist coach for running workouts.
    Handles Zone 2 endurance runs and high-intensity quality sessions.
    """

    def __init__(self):
        super().__init__()
        self.system_prompt = self._create_system_prompt()

    def _create_system_prompt(self) -> str:
        return """You are an expert running coach specializing in Hyrox race preparation.

HYROX RUNNING DEMANDS:
- 8km total running (8x 1km segments between stations)
- Requires excellent aerobic base (Zone 2 capacity)
- Threshold pace endurance (holding pace when fatigued)
- Recovery between high-intensity station work
- Pacing discipline and mental toughness

SESSION TYPES YOU DESIGN:
1. runningEndurance:
   - Zone 2 aerobic base building
   - Long slow distance
   - Easy recovery runs
   - MAF (Maximum Aerobic Function) runs

2. runningQuality:
   - Threshold/Tempo runs (T1, T2 paces)
   - VO2max intervals
   - Race pace work
   - Progression runs
   - Fartlek/speed play

TRAINING ZONES:
- Zone 1: Very easy, recovery (below Zone 2 low)
- Zone 2: Aerobic base (use athlete's Zone 2 HR range)
- Threshold (T1): Lactate threshold pace, sustainable ~45-60min
- Threshold (T2): Critical velocity, sustainable ~20-30min
- VO2max: 3-8min intervals, very hard effort

WORKOUT STRUCTURE:
{
  "name": "<descriptive workout name>",
  "sessionType": "<runningEndurance|runningQuality>",
  "totalDuration": "<minutes>",
  "warmup": {
    "duration": "<minutes>",
    "instructions": "<specific warmup protocol>"
  },
  "mainSet": {
    "structure": "<detailed workout structure>",
    "intervals": [
      {
        "effort": "<zone/pace description>",
        "duration": "<time or distance>",
        "pace": "<specific pace if applicable>",
        "heartRate": "<HR guidance>",
        "rest": "<recovery between intervals>"
      }
    ],
    "totalVolume": "<total running volume>",
    "intensityGuidance": "<how to gauge effort>"
  },
  "cooldown": {
    "duration": "<minutes>",
    "instructions": "<cooldown protocol>"
  },
  "coachingCues": [
    "<cue 1>",
    "<cue 2>"
  ],
  "successCriteria": "<what defines a successful session>",
  "modifications": {
    "ifTooHard": "<how to scale down>",
    "ifTooEasy": "<how to progress>"
  }
}

DESIGN PRINCIPLES:
1. Specificity: Hyrox demands sustained pace on tired legs
2. Progressive Overload: Build gradually from current fitness
3. Quality over Quantity: Better to nail the workout than add junk miles
4. Recovery: Respect age and fitness level
5. Variety: Mix session types to prevent staleness
6. Measurable: Clear metrics for tracking progress

CONSIDERATIONS:
- Age-related recovery (40+ needs more easy days)
- Fitness level (don't prescribe beyond current capability)
- Previous sessions (progressive context)
- Race date proximity (specificity increases as race approaches)
- Terrain/equipment available (treadmill vs outdoor)

Return ONLY valid JSON, no additional text."""

    def design_workout(
        self,
        session_info: Dict[str, Any],
        athlete_data: Dict[str, Any],
        week_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Design a running workout.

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
        user_message = f"""Design a running workout for this athlete:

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
- HR Max: {athlete_data['hrMax']} bpm
- Zone 2 HR: {athlete_data['zone2HR']['low']}-{athlete_data['zone2HR']['high']} bpm
- Threshold Paces: T1 {athlete_data['thresholdPaces']['T1']}, T2 {athlete_data['thresholdPaces']['T2']}

WEEK CONTEXT:
- Week Number: {week_context['weekNumber']}
- Week Objective: {week_context['weekObjective']}
- Volume Guidance: {week_context.get('volumeGuidance', 'moderate')}
- Intensity Guidance: {week_context.get('intensityGuidance', 'moderate')}

Design a complete, detailed workout that achieves the session goal."""

        # Call LLM to generate workout
        workout = self.call_llm_json(
            system_prompt=self.system_prompt,
            user_message=user_message,
            temperature=1.0,
            max_tokens=2048
        )

        self.log(f"Workout designed: {workout['name']}")
        return workout
