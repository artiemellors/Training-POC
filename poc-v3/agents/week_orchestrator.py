"""
Week Orchestrator Agent
Creates day-by-day session schedule for each week.
"""

from typing import Dict, Any, Optional
from .base_agent import BaseAgent


class WeekOrchestratorAgent(BaseAgent):
    """
    Weekly session scheduler that takes the week strategy and creates
    a detailed day-by-day plan with session assignments.
    """

    def __init__(self):
        super().__init__()
        self.system_prompt = self._create_system_prompt()

    def _create_system_prompt(self) -> str:
        return """You are an expert training scheduler for Hyrox athletes.

Your role is to take a weekly training objective and create a detailed day-by-day session schedule.

SESSION TYPES:
1. runningEndurance: Zone 2 aerobic base runs (low intensity, longer duration)
2. runningQuality: Threshold, tempo, or VO2max intervals (high intensity)
3. strengthMaximal: Heavy strength work, low reps (3-5 reps, 80-90%+ 1RM)
4. strengthExplosive: Power development, Olympic lifts, plyometrics
5. strengthEndurance: Station practice, EMOM/AMRAP circuits, muscular endurance
6. hyroxCombo: Combined run + station sessions (race simulation)
7. recovery: Easy movement, mobility, optional light activity

SPECIALIST COACHES:
- RunningCoach: Handles runningEndurance and runningQuality sessions
- StrengthCoach: Handles strengthMaximal and strengthExplosive sessions
- StrengthEnduranceCoach: Handles strengthEndurance sessions
- HyroxComboCoach: Handles hyroxCombo sessions

SCHEDULING PRINCIPLES:
1. High intensity sessions need 48h recovery between them
2. Avoid back-to-back hard sessions
3. Long runs typically on weekends
4. Combo sessions simulate race demands (later in week when fresher)
5. Respect athlete's available/rest days
6. 80/20 intensity distribution (80% easy, 20% hard)
7. Quality over quantity - don't over-schedule

INTENSITY LEVELS:
- Low: Zone 2 runs, easy recovery, mobility
- Moderate: Strength endurance, station practice
- High: Threshold/VO2max runs, maximal strength, explosive power, combos

TASK:
Create a day-by-day session schedule for the week that:
- Achieves the weekly objective
- Distributes intensity appropriately
- Allows adequate recovery
- Routes sessions to the right specialist coaches

OUTPUT FORMAT (JSON):
{
  "weekNumber": <number>,
  "weekObjective": "<from strategy>",
  "sessionSchedule": [
    {
      "dayOfWeek": "<monday|tuesday|wednesday|thursday|friday|saturday|sunday>",
      "sessionType": "<runningEndurance|runningQuality|strengthMaximal|strengthExplosive|strengthEndurance|hyroxCombo|recovery>",
      "assignedCoach": "<RunningCoach|StrengthCoach|StrengthEnduranceCoach|HyroxComboCoach>",
      "sessionGoal": "<specific objective for this session>",
      "intensityLevel": "<low|moderate|high>",
      "estimatedDuration": "<duration in minutes>",
      "keyFocus": "<primary training focus>"
    }
    // ... one entry per training day
  ],
  "weeklyIntensityDistribution": {
    "lowIntensitySessions": <count>,
    "moderateIntensitySessions": <count>,
    "highIntensitySessions": <count>,
    "totalSessions": <count>
  },
  "recoveryNotes": "<any important recovery considerations>"
}

IMPORTANT:
- Only schedule on available training days
- Respect preferred rest days
- Don't exceed sessions per week
- Ensure proper spacing of high intensity work
- Consider previous week's load if provided

Return ONLY valid JSON, no additional text."""

    def create_week_schedule(
        self,
        week_strategy: Dict[str, Any],
        athlete_data: Dict[str, Any],
        training_context: Dict[str, Any],
        previous_week: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create the session schedule for a specific week.

        Args:
            week_strategy: The weekly framework from BlockStrategist
            athlete_data: Athlete profile data
            training_context: Available days, sessions per week, etc.
            previous_week: Previous week's plan for progressive context

        Returns:
            Detailed session schedule for the week
        """
        week_num = week_strategy['weekNumber']
        self.log(f"Creating schedule for Week {week_num}...")

        # Build user message
        user_message = f"""Create a session schedule for this week:

WEEK STRATEGY:
- Week Number: {week_strategy['weekNumber']}
- Objective: {week_strategy['weekObjective']}
- Focus Areas: {', '.join(week_strategy['focusAreas'])}
- Volume Guidance: {week_strategy['volumeGuidance']}
- Intensity Guidance: {week_strategy['intensityGuidance']}
- Key Session Types: {', '.join(week_strategy['keySessionTypes'])}

TRAINING CONSTRAINTS:
- Available Days: {', '.join(training_context['availableDays'])}
- Preferred Rest Days: {', '.join(training_context['preferredRestDays'])}
- Sessions This Week: {training_context['sessionsPerWeek']}

ATHLETE CONTEXT:
- Age: {athlete_data['age']}
- Fitness Level: {athlete_data['fitnessLevel']}
- Zone 2 HR: {athlete_data['zone2HR']['low']}-{athlete_data['zone2HR']['high']} bpm
"""

        # Add previous week context if available
        if previous_week:
            user_message += f"""
PREVIOUS WEEK CONTEXT:
- Week {previous_week['weekNumber']} Objective: {previous_week.get('weekStrategy', {}).get('weekObjective', 'N/A')}
- Sessions Completed: {len(previous_week.get('sessions', []))}
- Use this to ensure progressive overload and appropriate recovery
"""

        user_message += "\nCreate a detailed day-by-day session schedule."

        # Call LLM to generate schedule
        schedule = self.call_llm_json(
            system_prompt=self.system_prompt,
            user_message=user_message,
            temperature=1.0,
            max_tokens=3072
        )

        self.log(f"Week {week_num} schedule created: {len(schedule['sessionSchedule'])} sessions")
        return schedule
