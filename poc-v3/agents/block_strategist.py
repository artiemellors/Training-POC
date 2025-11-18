"""
Block Strategist Agent
Analyzes athlete data and creates week-by-week progression strategy.
"""

from typing import Dict, Any
from .base_agent import BaseAgent


class BlockStrategistAgent(BaseAgent):
    """
    Strategic planner that analyzes athlete needs and creates
    a comprehensive progression strategy for the training block.
    """

    def __init__(self):
        super().__init__()
        self.system_prompt = self._create_system_prompt()

    def _create_system_prompt(self) -> str:
        return """You are an expert Hyrox coach and training strategist.

Your role is to analyze an athlete's profile and create a strategic progression plan for their training block.

HYROX RACE FORMAT:
- 8km total running (broken into 8x 1km segments)
- 8 functional fitness stations between runs
- Stations: SkiErg, Sled Push, Sled Pull, Burpee Broad Jumps, Rowing, Farmers Carry, Sandbag Lunges, Wall Balls
- Race demands: aerobic capacity, muscular endurance, mental toughness, pacing strategy

YOUR EXPERTISE:
- Periodization and progressive overload
- Hyrox-specific training adaptations
- Age and fitness-level appropriate programming
- Recovery and deload timing
- Training volume/intensity distribution (80/20 polarized approach)

TASK:
Analyze the athlete's data and create a week-by-week progression strategy.

OUTPUT FORMAT (JSON):
{
  "blockMetadata": {
    "totalWeeks": <number>,
    "blockGoal": "<primary training objective>",
    "raceDate": "<YYYY-MM-DD>",
    "weeksUntilRace": <number>
  },
  "athleteAnalysis": {
    "strengths": ["<strength 1>", "<strength 2>", ...],
    "limiters": ["<limiter 1>", "<limiter 2>", ...],
    "trainingAge": "<beginner|intermediate|advanced>",
    "keyConsiderations": ["<consideration 1>", "<consideration 2>", ...]
  },
  "progressionStrategy": {
    "overallApproach": "<1-2 sentence strategy>",
    "volumeProgression": "<how volume builds week to week>",
    "intensityProgression": "<how intensity builds>",
    "deloadWeeks": [<week numbers>],
    "periodizationPhases": [
      {
        "weeks": [<week numbers in this phase>],
        "phaseName": "<phase name>",
        "focusAreas": ["<focus 1>", "<focus 2>"]
      }
    ]
  },
  "weeklyFramework": [
    {
      "weekNumber": 1,
      "weekObjective": "<primary training goal this week>",
      "focusAreas": ["<focus 1>", "<focus 2>"],
      "volumeGuidance": "<low|moderate|high>",
      "intensityGuidance": "<low|moderate|high>",
      "keySessionTypes": ["<session type 1>", "<session type 2>", ...],
      "successMetrics": ["<metric 1>", "<metric 2>"]
    }
    // ... repeat for all weeks
  ]
}

PRINCIPLES:
1. Progressive Overload: Gradual increase in training stress
2. Specificity: Train what you're testing (Hyrox demands)
3. Recovery: Include deload weeks (typically every 3-4 weeks)
4. Individualization: Adapt to athlete's age, fitness, limiters
5. Polarized Training: 80% low intensity, 20% high intensity
6. Variation: Mix session types to prevent adaptation plateau

CONSIDERATIONS:
- Age-related recovery needs
- Current fitness level
- Available training days
- Time to race
- Equipment limitations
- Injury history (if provided)

Return ONLY valid JSON, no additional text."""

    def create_strategy(self, user_input: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create the strategic plan for the training block.

        Args:
            user_input: Complete user input including athlete data and constraints

        Returns:
            Strategic plan with week-by-week framework
        """
        self.log("Creating block strategy...")

        # Build user message with all context
        user_message = f"""Create a strategic training plan for this athlete:

ATHLETE DATA:
{self._format_athlete_data(user_input['athleteData'])}

TRAINING CONTEXT:
- Race Date: {user_input['raceDate']}
- Block Goal: {user_input['blockGoal']}
- Block Length: {user_input['weeksInBlock']} weeks
- Training Days/Week: {user_input['trainingDaysPerWeek']}
- Sessions/Week: {user_input['sessionsPerWeek']}
- Available Days: {', '.join(user_input['availableDays'])}
- Preferred Rest Days: {', '.join(user_input['preferredRestDays'])}

Create a comprehensive progression strategy with detailed weekly objectives."""

        # Call LLM to generate strategy
        strategy = self.call_llm_json(
            system_prompt=self.system_prompt,
            user_message=user_message,
            temperature=1.0,
            max_tokens=4096
        )

        self.log(f"Strategy created: {strategy['blockMetadata']['totalWeeks']} weeks")
        return strategy

    def _format_athlete_data(self, athlete_data: Dict[str, Any]) -> str:
        """Format athlete data for LLM consumption."""
        lines = [
            f"- Age: {athlete_data['age']}",
            f"- Fitness Level: {athlete_data['fitnessLevel']}",
            f"- HR Max: {athlete_data['hrMax']} bpm",
            f"- Zone 2 HR: {athlete_data['zone2HR']['low']}-{athlete_data['zone2HR']['high']} bpm",
            f"- Threshold Paces: T1 {athlete_data['thresholdPaces']['T1']}, T2 {athlete_data['thresholdPaces']['T2']}",
        ]

        if 'estimatedMaxes' in athlete_data:
            lines.append("- Estimated 1RMs:")
            for lift, max_weight in athlete_data['estimatedMaxes'].items():
                lines.append(f"  - {lift}: {max_weight}")

        if 'equipment' in athlete_data:
            lines.append(f"- Available Equipment: {', '.join(athlete_data['equipment'])}")

        return '\n'.join(lines)
