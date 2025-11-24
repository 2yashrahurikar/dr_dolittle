"""
Phase Transition Agent: Manages phase transitions

This agent wraps the PhaseTransitionService to handle phase transitions
in the agent-based architecture. It manages transitions based on explicit
requests, NLP detection, and state machine validation.

Usage:
    agent = PhaseTransitionAgent()
    result = await agent.transition_to(
        session=session,
        case=case,
        target_phase="Op Plan",
        transition_method="explicit",
        user=user
    )
"""
import logging
from typing import Dict, Any, Optional
from app.services.medical_prep.phase_transition_service import PhaseTransitionService
from app.models.medical_prep.session import Session
from app.models.medical_prep.case import Case
from app.models.user import User

logger = logging.getLogger(__name__)


class PhaseTransitionAgent:
    """Agent for managing phase transitions"""
    
    def __init__(self):
        """Initialize phase transition agent."""
        self.transition_service = PhaseTransitionService()
    
    async def transition_to(
        self,
        session: Session,
        case: Case,
        target_phase: str,
        transition_method: str,
        user: User
    ) -> Dict[str, Any]:
        """
        Transition session to target phase.
        
        Args:
            session: Current session
            case: Case being simulated
            target_phase: Target phase name
            transition_method: How transition occurred ("explicit", "nlp", "examiner")
            user: Current user (for permission checks)
            
        Returns:
            Dictionary containing:
                - from_phase: Phase transitioned from
                - to_phase: Phase transitioned to
                - transition_method: How transition occurred
                - message: Response message
                - is_successful: Whether transition was successful
        """
        return await self.transition_service.transition_to(
            session=session,
            case=case,
            target_phase=target_phase,
            transition_method=transition_method,
            user=user
        )
    
    async def detect_and_transition(
        self,
        session: Session,
        case: Case,
        message: str,
        user: User
    ) -> Optional[Dict[str, Any]]:
        """
        Detect phase transition intent and transition if detected.
        
        Args:
            session: Current session
            case: Case being simulated
            message: Candidate's message
            user: Current user
            
        Returns:
            Transition result dictionary or None if no transition detected
        """
        return await self.transition_service.detect_and_transition(
            session=session,
            case=case,
            message=message,
            user=user
        )
    
    async def transition_to_next(
        self,
        session: Session,
        case: Case,
        user: User
    ) -> Dict[str, Any]:
        """
        Transition to next phase in sequence.
        
        Args:
            session: Current session
            case: Case being simulated
            user: Current user
            
        Returns:
            Transition result dictionary
        """
        return await self.transition_service.transition_to_next(
            session=session,
            case=case,
            user=user
        )

