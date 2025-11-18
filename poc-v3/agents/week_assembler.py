"""
Week Assembler
Non-LLM data organizer that collects designed sessions into week structure.
"""

from typing import Dict, Any, List


class WeekAssembler:
    """
    Pure Python data organizer (non-LLM).
    Collects designed workouts and assembles them into a structured week.
    """

    def __init__(self):
        self.name = "WeekAssembler"

    def assemble_week(
        self,
        week_strategy: Dict[str, Any],
        week_schedule: Dict[str, Any],
        designed_sessions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Assemble all designed sessions into a complete week structure.

        Args:
            week_strategy: The weekly framework from BlockStrategist
            week_schedule: The session schedule from WeekOrchestrator
            designed_sessions: List of designed workouts from specialist coaches

        Returns:
            Complete week plan with all sessions and metadata
        """
        week_number = week_strategy['weekNumber']
        print(f"[INFO] WeekAssembler: Assembling week {week_number}...")

        # Sort sessions by day of week
        day_order = {
            'monday': 1,
            'tuesday': 2,
            'wednesday': 3,
            'thursday': 4,
            'friday': 5,
            'saturday': 6,
            'sunday': 7
        }

        sorted_sessions = sorted(
            designed_sessions,
            key=lambda s: day_order.get(s.get('dayOfWeek', 'monday'), 0)
        )

        # Calculate week metrics
        week_metrics = self._calculate_week_metrics(sorted_sessions, week_schedule)

        # Assemble complete week structure
        assembled_week = {
            "weekNumber": week_number,
            "weekStrategy": week_strategy,
            "weekSchedule": week_schedule,
            "sessions": sorted_sessions,
            "weekMetrics": week_metrics
        }

        print(f"[INFO] WeekAssembler: Week {week_number} assembled - {len(sorted_sessions)} sessions")
        return assembled_week

    def _calculate_week_metrics(
        self,
        sessions: List[Dict[str, Any]],
        week_schedule: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate aggregate metrics for the week.

        Args:
            sessions: List of designed workout sessions
            week_schedule: The session schedule with intensity distribution

        Returns:
            Dictionary of week-level metrics
        """
        total_sessions = len(sessions)

        # Get intensity distribution from schedule
        intensity_dist = week_schedule.get('weeklyIntensityDistribution', {})

        # Count session types
        session_types = {}
        for session in sessions:
            workout = session.get('workout', {})
            session_type = workout.get('sessionType', 'unknown')
            session_types[session_type] = session_types.get(session_type, 0) + 1

        # Estimate total duration
        total_duration = 0
        for session in sessions:
            workout = session.get('workout', {})
            duration_str = workout.get('totalDuration', '60')
            # Extract number from duration string (e.g., "60 minutes" -> 60)
            try:
                duration = int(''.join(filter(str.isdigit, duration_str)))
                total_duration += duration
            except (ValueError, TypeError):
                total_duration += 60  # Default 60 minutes if can't parse

        metrics = {
            "totalSessions": total_sessions,
            "sessionTypes": session_types,
            "intensityDistribution": {
                "low": intensity_dist.get('lowIntensitySessions', 0),
                "moderate": intensity_dist.get('moderateIntensitySessions', 0),
                "high": intensity_dist.get('highIntensitySessions', 0)
            },
            "estimatedTotalDuration": f"{total_duration} minutes",
            "estimatedTotalHours": round(total_duration / 60, 1)
        }

        return metrics

    def log(self, message: str, level: str = "INFO"):
        """Log a message."""
        print(f"[{level}] {self.name}: {message}")
