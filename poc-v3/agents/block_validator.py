"""
Block Validator Agent
Safety and quality assurance for complete training blocks.
"""

from typing import Dict, Any, List
from .base_agent import BaseAgent


class BlockValidatorAgent(BaseAgent):
    """
    Quality assurance agent that validates complete training blocks
    for safety, progressive overload, and effective programming.
    """

    def __init__(self):
        super().__init__()
        self.system_prompt = self._create_system_prompt()

    def _create_system_prompt(self) -> str:
        return """You are an expert training program validator and safety analyst.

Your role is to review complete training blocks and identify:
1. Safety concerns (overtraining, injury risk, inadequate recovery)
2. Programming effectiveness (progressive overload, specificity, variety)
3. Intensity distribution (80/20 rule compliance)
4. Recovery adequacy (deload timing, rest days)
5. Recommendations for improvement

VALIDATION CRITERIA:

1. PROGRESSIVE OVERLOAD:
   - Volume increases gradually (not >10% per week)
   - Intensity progresses logically
   - Deload weeks present (every 3-4 weeks)
   - Recovery weeks before race

2. INTENSITY DISTRIBUTION:
   - ~80% low intensity (Zone 2, easy strength)
   - ~20% high intensity (threshold+, max strength, combos)
   - Not too many hard days back-to-back

3. RECOVERY PATTERNS:
   - 48h between high intensity sessions
   - Rest days scheduled
   - Age-appropriate volume (40+ needs more recovery)
   - No 3+ consecutive hard days

4. HYROX SPECIFICITY:
   - Station practice included
   - Run + station combinations
   - All 8 stations addressed over block
   - Race simulations (if appropriate for timing)

5. SAFETY RED FLAGS:
   - Excessive volume jumps
   - Too many high intensity sessions
   - Inadequate rest days
   - Missing deload weeks
   - Back-to-back hard sessions
   - Age-inappropriate programming

OUTPUT FORMAT (JSON):
{
  "validationStatus": "<APPROVED|APPROVED_WITH_NOTES|NEEDS_REVISION>",
  "overallAssessment": "<1-2 sentence summary>",
  "progressionAnalysis": {
    "volumeProgression": {
      "status": "<good|concern|issue>",
      "notes": "<analysis>"
    },
    "intensityProgression": {
      "status": "<good|concern|issue>",
      "notes": "<analysis>"
    },
    "deloadWeeks": {
      "status": "<good|concern|issue>",
      "scheduledWeeks": [<week numbers>],
      "notes": "<analysis>"
    }
  },
  "intensityDistribution": {
    "status": "<good|concern|issue>",
    "overallRatio": "<percentage breakdown>",
    "weeklyBreakdown": [
      {
        "week": <number>,
        "lowIntensity": <count>,
        "moderateIntensity": <count>,
        "highIntensity": <count>,
        "assessment": "<good|concern|issue>"
      }
    ],
    "notes": "<analysis>"
  },
  "recoveryAdequacy": {
    "status": "<good|concern|issue>",
    "restDaysPerWeek": <average>,
    "highIntensitySpacing": "<analysis of spacing>",
    "ageAppropriate": "<analysis for athlete's age>",
    "notes": "<analysis>"
  },
  "hyroxSpecificity": {
    "status": "<good|concern|issue>",
    "stationCoverage": [<stations addressed>],
    "combos": <number of combo sessions>,
    "raceSimulations": <number of race sims>,
    "notes": "<analysis>"
  },
  "safetyFlags": [
    {
      "severity": "<critical|warning|info>",
      "issue": "<description>",
      "location": "<week number or range>",
      "recommendation": "<how to fix>"
    }
  ],
  "recommendations": [
    "<recommendation 1>",
    "<recommendation 2>",
    "<recommendation 3>"
  ],
  "strengths": [
    "<strength 1>",
    "<strength 2>"
  ]
}

VALIDATION STATUS DEFINITIONS:
- APPROVED: Safe and effective, ready to use
- APPROVED_WITH_NOTES: Safe but could be improved, notes provided
- NEEDS_REVISION: Safety concerns or major programming issues, must be fixed

IMPORTANT:
- Prioritize athlete safety over everything
- Consider age and fitness level in assessment
- Be specific in recommendations
- Identify both strengths and areas for improvement
- Focus on actionable feedback

Return ONLY valid JSON, no additional text."""

    def validate_block(
        self,
        training_block: Dict[str, Any],
        athlete_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate a complete training block.

        Args:
            training_block: Complete training block with all weeks
            athlete_data: Athlete profile for context

        Returns:
            Validation report with status and recommendations
        """
        self.log("Validating training block...")

        # Extract relevant information for validation
        block_summary = self._create_block_summary(training_block)

        # Build user message
        user_message = f"""Validate this training block for safety and effectiveness:

ATHLETE PROFILE:
- Age: {athlete_data['age']}
- Fitness Level: {athlete_data['fitnessLevel']}
- Training Days/Week: {len(training_block['weeklyPlans'][0]['weekStrategy'].get('keySessionTypes', []))}

BLOCK OVERVIEW:
{block_summary}

Perform a comprehensive validation and provide detailed feedback."""

        # Call LLM to validate
        validation = self.call_llm_json(
            system_prompt=self.system_prompt,
            user_message=user_message,
            temperature=0.5,  # Lower temperature for more consistent validation
            max_tokens=4096
        )

        status = validation['validationStatus']
        self.log(f"Validation complete: {status}")

        # Log any critical safety flags
        safety_flags = validation.get('safetyFlags', [])
        critical_flags = [f for f in safety_flags if f.get('severity') == 'critical']
        if critical_flags:
            self.log(f"CRITICAL: {len(critical_flags)} critical safety issues found", level="WARNING")

        return validation

    def _create_block_summary(self, training_block: Dict[str, Any]) -> str:
        """
        Create a concise summary of the training block for validation.

        Args:
            training_block: Complete training block

        Returns:
            Formatted summary string
        """
        lines = []
        lines.append(f"Total Weeks: {len(training_block['weeklyPlans'])}")
        lines.append(f"Block Goal: {training_block['blockStrategy']['blockMetadata']['blockGoal']}")
        lines.append("")
        lines.append("WEEKLY BREAKDOWN:")

        for week_plan in training_block['weeklyPlans']:
            week_num = week_plan['weekNumber']
            week_strategy = week_plan['weekStrategy']
            week_metrics = week_plan.get('weekMetrics', {})

            lines.append(f"\nWeek {week_num}:")
            lines.append(f"  Objective: {week_strategy['weekObjective']}")
            lines.append(f"  Volume: {week_strategy.get('volumeGuidance', 'N/A')}")
            lines.append(f"  Intensity: {week_strategy.get('intensityGuidance', 'N/A')}")
            lines.append(f"  Sessions: {week_metrics.get('totalSessions', 0)}")

            # Intensity distribution
            intensity = week_metrics.get('intensityDistribution', {})
            lines.append(f"  Intensity Mix: {intensity.get('low', 0)} low, "
                        f"{intensity.get('moderate', 0)} moderate, "
                        f"{intensity.get('high', 0)} high")

            # Session types
            session_types = week_metrics.get('sessionTypes', {})
            if session_types:
                types_str = ", ".join([f"{k}: {v}" for k, v in session_types.items()])
                lines.append(f"  Types: {types_str}")

        return '\n'.join(lines)
