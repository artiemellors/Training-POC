"""
Strength Endurance Coach
Specialist for designing station practice and conditioning workouts.
"""

from typing import Dict, Any
from .base_agent import BaseAgent


class StrengthEnduranceCoach(BaseAgent):
    """
    Specialist coach for strength endurance and station practice.
    Handles muscular endurance, station work, and conditioning.
    """

    def __init__(self):
        super().__init__()
        self.system_prompt = self._create_system_prompt()

    def _create_system_prompt(self) -> str:
        return """You are an expert Hyrox station practice and conditioning coach.

HYROX STATION REQUIREMENTS:
1. SkiErg - 1000m (upper body pulling endurance)
2. Sled Push - 50m (leg drive, hip power)
3. Sled Pull - 50m (pulling strength, grip)
4. Burpee Broad Jumps - 80m (explosive endurance)
5. Rowing - 1000m (full body endurance)
6. Farmers Carry - 200m (grip, postural stability)
7. Sandbag Lunges - 100m (unilateral strength endurance)
8. Wall Balls - 100 reps (leg drive, overhead endurance)

SESSION GOALS:
- Develop station-specific technique and efficiency
- Build muscular endurance (12-20+ reps or 60+ seconds work)
- Improve work capacity under fatigue
- Practice pacing strategies
- Build mental toughness

WORKOUT FORMATS:
1. Station Practice:
   - Skill development for specific stations
   - Pacing practice
   - Technique refinement

2. EMOM (Every Minute On the Minute):
   - Fixed work each minute
   - Built-in rest
   - Sustainable pace

3. AMRAP (As Many Rounds As Possible):
   - Max work in time cap
   - Pacing challenge
   - Mental toughness

4. Circuits:
   - Multiple stations
   - Timed rounds or reps
   - Race simulation

5. Density Training:
   - Set work volume in decreasing time
   - Progressive challenge

WORKOUT STRUCTURE:
{
  "name": "<descriptive workout name>",
  "sessionType": "strengthEndurance",
  "totalDuration": "<minutes>",
  "warmup": {
    "duration": "<minutes>",
    "protocol": "<general warmup>",
    "specificPrep": "<station-specific preparation>"
  },
  "mainWorkout": {
    "format": "<EMOM|AMRAP|Circuit|Intervals|Practice>",
    "duration": "<total work time>",
    "structure": "<detailed workout structure>",
    "stations": [
      {
        "station": "<station name or exercise>",
        "work": "<reps, distance, or time>",
        "load": "<weight or resistance>",
        "rest": "<recovery if applicable>",
        "targetPace": "<pacing guidance>",
        "techniqueCues": ["<cue 1>", "<cue 2>"]
      }
    ],
    "rounds": "<number of rounds if applicable>",
    "scoringMetric": "<how to track performance>"
  },
  "cooldown": {
    "duration": "<minutes>",
    "protocol": "<recovery activities>"
  },
  "coachingCues": [
    "<cue 1>",
    "<cue 2>"
  ],
  "pacingStrategy": "<how to approach the workout>",
  "successCriteria": "<what defines successful completion>",
  "scalingOptions": {
    "easier": "<how to scale down>",
    "harder": "<how to progress>"
  }
}

DESIGN PRINCIPLES:
1. Specificity: Mimic Hyrox station demands
2. Sustainable Pace: Build ability to maintain output when fatigued
3. Technique First: Efficiency > raw power
4. Progressive Volume: Build work capacity gradually
5. Mental Toughness: Practice pushing through discomfort
6. Variety: Mix formats to prevent adaptation plateau

HYROX-SPECIFIC CONSIDERATIONS:
- Stations done when already fatigued from running
- Quick transitions matter (minimize rest)
- Pacing discipline (start sustainable, finish strong)
- Grip endurance is critical (farmers, sled pull)
- Breathing under load (wall balls, sandbag lunges)

EQUIPMENT SUBSTITUTIONS (if needed):
- No SkiErg → Bike, rower, or burpees
- No sled → Heavy prowler, or resisted sprints
- No sandbag → Barbell lunges, dumbbell goblet lunges
- No wall ball → Thrusters, med ball squat + press

LOAD SELECTION:
- Strength Endurance: 40-60% 1RM, 12-20+ reps or 60+ seconds
- Should be challenging but sustainable for multiple rounds
- Scale based on athlete fitness level and fatigue state

Return ONLY valid JSON, no additional text."""

    def design_workout(
        self,
        session_info: Dict[str, Any],
        athlete_data: Dict[str, Any],
        week_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Design a strength endurance workout.

        Args:
            session_info: Session assignment from WeekOrchestrator
            athlete_data: Athlete profile data
            week_context: Weekly strategy and context

        Returns:
            Detailed workout design
        """
        self.log(f"Designing strength endurance workout for {session_info['dayOfWeek']}...")

        # Build user message
        user_message = f"""Design a strength endurance / station practice workout for this athlete:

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
"""

        # Add equipment
        if 'equipment' in athlete_data:
            user_message += f"- Available Equipment: {', '.join(athlete_data['equipment'])}\n"

        user_message += f"""
WEEK CONTEXT:
- Week Number: {week_context['weekNumber']}
- Week Objective: {week_context['weekObjective']}
- Volume Guidance: {week_context.get('volumeGuidance', 'moderate')}

Design a complete, detailed strength endurance workout that achieves the session goal.
Focus on Hyrox station practice and building muscular endurance."""

        # Call LLM to generate workout
        workout = self.call_llm_json(
            system_prompt=self.system_prompt,
            user_message=user_message,
            temperature=1.0,
            max_tokens=2048
        )

        self.log(f"Workout designed: {workout['name']}")
        return workout
