"""
Timer Agent: Manages phase timers and time warnings

This agent tracks time spent in each phase and provides:
- Time remaining warnings
- Suggestions to move to next phase
- Time-based signals for workflow

Usage:
    agent = TimerAgent()
    time_status = await agent.check_time(
        phase="Workup",
        time_limit=10,  # minutes
        elapsed=8  # minutes
    )
"""
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from app.models.medical_prep.session import Session

logger = logging.getLogger(__name__)


class TimerAgent:
    """
    Agent for managing phase timers and time warnings.
    
    This agent helps track time spent in phases and provides warnings
    when approaching time limits.
    """
    
    def __init__(self):
        """Initialize timer agent"""
        pass
    
    async def check_time(
        self,
        phase: str,
        time_limit: Optional[int] = None,
        elapsed: Optional[int] = None,
        session: Optional[Session] = None
    ) -> Dict[str, Any]:
        """
        Check time status for a phase.
        
        Args:
            phase: Current phase name
            time_limit: Time limit for phase in minutes (optional)
            elapsed: Time elapsed in minutes (optional)
            session: Session object (optional, used to calculate elapsed time)
        
        Returns:
            Dictionary with time status:
            {
                "time_remaining": int,  # Minutes remaining
                "elapsed": int,  # Minutes elapsed
                "warning": Optional[str],  # Warning message if approaching limit
                "should_advance": bool,  # Whether to suggest advancing phase
                "percentage_used": float  # Percentage of time used
            }
        """
        # Calculate elapsed time if session provided
        if session and elapsed is None:
            elapsed = await self._calculate_elapsed_time(session, phase)
        
        # Default time limits per phase (in minutes)
        default_limits = {
            "Case Intro": 2,
            "Workup": 10,
            "Op Plan": 5,
            "Intraop": 10,
            "Complication": 5,
            "Post-op": 5,
            "Debrief": 3
        }
        
        # Use provided limit or default
        if time_limit is None:
            time_limit = default_limits.get(phase, 10)
        
        # Calculate remaining time
        if elapsed is None:
            elapsed = 0
        
        time_remaining = max(0, time_limit - elapsed)
        percentage_used = (elapsed / time_limit * 100) if time_limit > 0 else 0
        
        # Generate warning
        warning = None
        should_advance = False
        
        if percentage_used >= 90:
            warning = f"⚠️ Less than {time_remaining} minute(s) remaining in {phase} phase."
            should_advance = True
        elif percentage_used >= 75:
            warning = f"⏱️ {time_remaining} minute(s) remaining in {phase} phase."
        elif percentage_used >= 50:
            warning = f"⏰ About {time_remaining} minute(s) remaining in {phase} phase."
        
        return {
            "time_remaining": time_remaining,
            "elapsed": elapsed,
            "time_limit": time_limit,
            "warning": warning,
            "should_advance": should_advance,
            "percentage_used": percentage_used
        }
    
    async def _calculate_elapsed_time(self, session: Session, phase: str) -> int:
        """
        Calculate elapsed time in current phase.
        
        Args:
            session: Session object
            phase: Current phase name
        
        Returns:
            Elapsed time in minutes
        """
        if not session.phase_history:
            # If no transitions, calculate from session start
            if session.started_at:
                elapsed = (datetime.utcnow() - session.started_at).total_seconds() / 60
                return int(elapsed)
            return 0
        
        # Find when we entered current phase
        phase_entry_time = None
        
        # Find the last transition to current phase
        for transition in reversed(session.phase_history):
            if transition.get("to_phase") == phase:
                phase_entry_time = transition.get("timestamp")
                break
        
        # If no transition found, use session start
        if not phase_entry_time:
            phase_entry_time = session.started_at
        
        if not phase_entry_time:
            return 0
        
        # Calculate elapsed time
        if isinstance(phase_entry_time, str):
            # Parse string timestamp
            try:
                phase_entry_time = datetime.fromisoformat(phase_entry_time.replace('Z', '+00:00'))
            except:
                return 0
        
        elapsed = (datetime.utcnow() - phase_entry_time).total_seconds() / 60
        return int(elapsed)
    
    def get_phase_time_limit(self, phase: str) -> int:
        """
        Get default time limit for a phase.
        
        Args:
            phase: Phase name
        
        Returns:
            Time limit in minutes
        """
        default_limits = {
            "Case Intro": 2,
            "Workup": 10,
            "Op Plan": 5,
            "Intraop": 10,
            "Complication": 5,
            "Post-op": 5,
            "Debrief": 3
        }
        
        return default_limits.get(phase, 10)
    
    async def check_total_time(self, session: Session) -> Dict[str, Any]:
        """
        Check total time spent in session.
        
        Args:
            session: Session object
        
        Returns:
            Dictionary with total time status
        """
        if not session.started_at:
            return {
                "total_elapsed": 0,
                "total_limit": 60,  # Default 60 minutes
                "time_remaining": 60,
                "warning": None
            }
        
        # Calculate total elapsed time
        elapsed = (datetime.utcnow() - session.started_at).total_seconds() / 60
        total_limit = 60  # Default 60 minutes for full case
        
        time_remaining = max(0, total_limit - elapsed)
        percentage_used = (elapsed / total_limit * 100) if total_limit > 0 else 0
        
        warning = None
        if percentage_used >= 90:
            warning = f"⚠️ Less than {int(time_remaining)} minute(s) remaining in session."
        elif percentage_used >= 75:
            warning = f"⏱️ {int(time_remaining)} minute(s) remaining in session."
        
        return {
            "total_elapsed": int(elapsed),
            "total_limit": total_limit,
            "time_remaining": int(time_remaining),
            "warning": warning,
            "percentage_used": percentage_used
        }

