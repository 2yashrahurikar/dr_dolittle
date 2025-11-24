"""
Phase Transition Service: Manage phase transitions in oral boards simulation

This service manages phase transitions based on:
- Explicit user requests
- NLP detection of phase transition intent
- Phase state machine validation
- Session state updates

Usage:
    transition_service = PhaseTransitionService()
    result = await transition_service.transition_to(
        session=session,
        case=case,
        target_phase="Op Plan",
        transition_method="explicit",
        user=user
    )
"""
import logging
from typing import Dict, Any, Optional
from fastapi import HTTPException, status
from app.models.medical_prep.session import Session
from app.models.medical_prep.case import Case
from app.models.user import User
from app.core.database import get_database
from app.utils.medical_prep.phase_state_machine import PhaseStateMachine
from app.utils.medical_prep.phase_transition_detector import PhaseTransitionDetector
from bson import ObjectId
from datetime import datetime

logger = logging.getLogger(__name__)


class PhaseTransitionService:
    """Service for managing phase transitions"""
    
    def __init__(self):
        """Initialize phase transition service."""
        self.detector = PhaseTransitionDetector()
    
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
        
        This method validates the transition, updates the session state,
        and records the phase transition.
        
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
                
        Raises:
            HTTPException: If transition is not allowed or session is not in progress
        """
        db = get_database()
        
        # Check if session is still in progress
        if session.status.value != "in_progress":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Session is {session.status.value}. Cannot transition phases."
            )
        
        # Initialize state machine
        state_machine = PhaseStateMachine(case=case, session=session)
        
        # Validate transition
        can_transition, reason = state_machine.can_transition_to(target_phase)
        if not can_transition:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot transition to '{target_phase}': {reason}"
            )
        
        # Get phase configuration
        phase_config = state_machine.get_phase_config(target_phase)
        if not phase_config:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Phase '{target_phase}' not found in case"
            )
        
        # Record phase transition
        from_phase = session.current_phase
        phase_transition = {
            "from_phase": from_phase,
            "to_phase": target_phase,
            "transition_method": transition_method,
            "timestamp": datetime.utcnow()
        }
        
        # Update session
        session.current_phase = target_phase
        if not session.phase_history:
            session.phase_history = []
        session.phase_history.append(phase_transition)
        
        # Update session in database
        await db.sessions.update_one(
            {"_id": ObjectId(session.id)},
            {
                "$set": {
                    "current_phase": session.current_phase,
                    "phase_history": session.phase_history,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        return {
            "from_phase": from_phase,
            "to_phase": target_phase,
            "transition_method": transition_method,
            "message": f"Transitioned from {from_phase} to {target_phase}",
            "is_successful": True
        }
    
    async def detect_and_transition(
        self,
        session: Session,
        case: Case,
        message: str,
        user: User
    ) -> Optional[Dict[str, Any]]:
        """
        Detect phase transition intent and transition if detected.
        
        This method parses a candidate's message to detect if they want
        to transition to a different phase, and if so, processes the transition.
        
        Args:
            session: Current session
            case: Case being simulated
            message: Candidate's message
            user: Current user
            
        Returns:
            Transition result dictionary or None if no transition detected
        """
        # Get available phases
        available_phases = [phase.get("name") for phase in (case.phases or [])]
        if not available_phases:
            return None
        
        # Detect transition intent
        detected_phase = await self.detector.detect_transition(
            message=message,
            current_phase=session.current_phase,
            available_phases=available_phases
        )
        
        if not detected_phase:
            # If "next" was detected, get next phase from state machine
            state_machine = PhaseStateMachine(case=case, session=session)
            detected_phase = state_machine.get_next_phase()
        
        if not detected_phase:
            return None
        
        # Transition to detected phase
        return await self.transition_to(
            session=session,
            case=case,
            target_phase=detected_phase,
            transition_method="nlp",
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
        
        This method transitions to the next phase in the standard phase order.
        
        Args:
            session: Current session
            case: Case being simulated
            user: Current user
            
        Returns:
            Transition result dictionary
            
        Raises:
            HTTPException: If no next phase exists
        """
        # Initialize state machine
        state_machine = PhaseStateMachine(case=case, session=session)
        
        # Get next phase
        next_phase = state_machine.get_next_phase()
        if not next_phase:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No next phase available. Already at final phase."
            )
        
        # Transition to next phase
        return await self.transition_to(
            session=session,
            case=case,
            target_phase=next_phase,
            transition_method="explicit",
            user=user
        )

