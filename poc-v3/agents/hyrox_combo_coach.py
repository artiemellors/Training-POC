"""
Hyrox Combo Coach
Specialist for designing combined run + station simulation workouts.
"""

from typing import Dict, Any
from .base_agent import BaseAgent


class HyroxComboCoach(BaseAgent):
    """
    Specialist coach for Hyrox race simulations.
    Handles combined run + station workouts that mimic race demands.
    """

    def __init__(self):
        super().__init__()
        self.system_prompt = self._create_system_prompt()

    def _create_system_prompt(self) -> str:
        return """You are an expert Hyrox race simulation coach.

HYROX RACE FORMAT:
1km run → SkiErg 1000m
1km run → Sled Push 50m
1km run → Sled Pull 50m
1km run → Burpee Broad Jumps 80m
1km run → Rowing 1000m
1km run → Farmers Carry 200m
1km run → Sandbag Lunges 100m
1km run → Wall Balls 100 reps

Total: 8km running + 8 functional fitness stations

SESSION GOALS:
- Simulate race demands (running on tired legs, stations when breathless)
- Practice transitions (run → station → run)
- Develop pacing strategies
- Build mental toughness for sustained effort
- Test race-day nutrition/hydration strategies

COMBO WORKOUT TYPES:
1. Full Simulation:
   - Complete or near-complete race simulation
   - 8 x (1km run + station)
   - Use late in training cycle

2. Partial Simulation:
   - 3-5 segments
   - Specific station focus
   - Lower volume than race

3. Brick Sessions:
   - Repeated run + station sets
   - E.g., 4 x (800m run + 500m row)
   - Build specific adaptations

4. Station Gauntlet:
   - All 8 stations with short runs between
   - Focus on station endurance
   - Shorter runs (400-800m)

5. Progression Sessions:
   - Start easy, finish at race pace or harder
   - Practice negative split pacing
   - Mental training

WORKOUT STRUCTURE:
{
  "name": "<descriptive workout name>",
  "sessionType": "hyroxCombo",
  "totalDuration": "<minutes>",
  "raceSimulationLevel": "<full|partial|brick|gauntlet>",
  "warmup": {
    "duration": "<minutes>",
    "protocol": "<comprehensive warmup for both running and stations>",
    "specificPrep": "<race-day activation routine>"
  },
  "mainWorkout": {
    "format": "<simulation structure>",
    "segments": [
      {
        "segmentNumber": <number>,
        "run": {
          "distance": "<meters or km>",
          "targetPace": "<pace per km>",
          "effort": "<perceived effort or HR guidance>"
        },
        "station": {
          "name": "<station name>",
          "work": "<reps or distance>",
          "load": "<weight if applicable>",
          "targetTime": "<goal completion time>",
          "techniqueCues": ["<cue 1>", "<cue 2>"]
        },
        "transition": {
          "maxTime": "<transition target>",
          "notes": "<transition practice points>"
        }
      }
    ],
    "totalVolume": {
      "running": "<total run distance>",
      "stations": "<number of stations>"
    },
    "pacingGuidance": "<overall pacing strategy>"
  },
  "cooldown": {
    "duration": "<minutes>",
    "protocol": "<thorough recovery protocol>"
  },
  "coachingCues": [
    "<cue 1>",
    "<cue 2>"
  ],
  "mentalStrategy": "<mental approach for this session>",
  "successCriteria": "<what defines successful completion>",
  "raceDayPractice": [
    "<element 1: e.g., nutrition timing>",
    "<element 2: e.g., warmup routine>"
  ]
}

DESIGN PRINCIPLES:
1. Specificity: Mimic race demands as closely as possible
2. Progressive Volume: Build from partial to full simulations
3. Pacing Practice: Learn to manage effort across segments
4. Transition Efficiency: Minimize time between run and station
5. Mental Toughness: Practice sustained discomfort
6. Recovery Awareness: These sessions are very demanding

PACING STRATEGIES:
- Even Effort: Same perceived effort all segments (pace will slow)
- Even Pace: Hold same pace (effort increases - advanced athletes)
- Negative Split: Start conservative, finish strong
- Station Focus: Easy runs, hard stations
- Run Focus: Threshold runs, easier stations

TRAINING CYCLE TIMING:
- Early Block: Partial sims, 3-4 segments, technique focus
- Mid Block: 5-6 segments, pacing practice
- Late Block: Full or near-full simulations, race pace practice
- Taper: Reduced volume simulations, sharpening

INTENSITY GUIDANCE:
- Combo sessions are HIGH intensity overall
- Individual segments may be moderate, but cumulative stress is high
- Require 48-72h recovery before next hard session
- Only 1-2 combo sessions per week maximum

CONSIDERATIONS:
- These are the most demanding sessions
- Age and recovery capacity (40+ needs extra recovery)
- Time in training cycle (don't do full sim too early)
- Equipment availability (modify stations if needed)
- Weather (outdoor runs vs treadmill)

Return ONLY valid JSON, no additional text."""

    def design_workout(
        self,
        session_info: Dict[str, Any],
        athlete_data: Dict[str, Any],
        week_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Design a Hyrox combo workout.

        Args:
            session_info: Session assignment from WeekOrchestrator
            athlete_data: Athlete profile data
            week_context: Weekly strategy and context

        Returns:
            Detailed workout design
        """
        self.log(f"Designing Hyrox combo workout for {session_info['dayOfWeek']}...")

        # Build user message
        user_message = f"""Design a Hyrox combination (run + station) workout for this athlete:

SESSION ASSIGNMENT:
- Day: {session_info['dayOfWeek']}
- Session Type: {session_info['sessionType']}
- Session Goal: {session_info['sessionGoal']}
- Intensity Level: {session_info['intensityLevel']}
- Estimated Duration: {session_info['estimatedDuration']} minutes
- Key Focus: {session_info['keyFocus']}

ATHLETE DATA:
- Age: {athlete_data['age']}
- Fitness Level: {athlete_data['fitnessLevel']}
- Zone 2 HR: {athlete_data['zone2HR']['low']}-{athlete_data['zone2HR']['high']} bpm
- Threshold Paces: T1 {athlete_data['thresholdPaces']['T1']}, T2 {athlete_data['thresholdPaces']['T2']}
"""

        # Add equipment
        if 'equipment' in athlete_data:
            user_message += f"- Available Equipment: {', '.join(athlete_data['equipment'])}\n"

        user_message += f"""
WEEK CONTEXT:
- Week Number: {week_context['weekNumber']}
- Week Objective: {week_context['weekObjective']}
- Volume Guidance: {week_context.get('volumeGuidance', 'moderate')}

Design a complete Hyrox combination workout that simulates race demands.
This should be a challenging session that practices running with stations."""

        # Call LLM to generate workout
        workout = self.call_llm_json(
            system_prompt=self.system_prompt,
            user_message=user_message,
            temperature=1.0,
            max_tokens=3072
        )

        self.log(f"Workout designed: {workout['name']}")
        return workout
