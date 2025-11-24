"""
Dialogue Service: Dialogue orchestration for oral boards simulation

This service orchestrates the dialogue flow between the examiner and candidate.
It handles:
- Processing candidate messages
- Generating examiner responses
- Managing turn logs
- Tracking disclosed information
- Enforcing turn limits

Usage:
    dialogue_service = DialogueService()
    result = await dialogue_service.process_message(
        session=session,
        case=case,
        candidate_message="I'd like to see the physical exam findings."
    )
"""
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import HTTPException, status
from app.services.medical_prep.examiner_service import ExaminerService
from app.services.medical_prep.session_service import SessionService
from app.models.medical_prep.session import Session
from app.models.medical_prep.case import Case
from app.models.medical_prep.turn_log import TurnLog
from app.models.user import User
from app.core.database import get_database
from bson import ObjectId

logger = logging.getLogger(__name__)


class DialogueService:
    """Service for orchestrating dialogue in oral boards simulation"""
    
    def __init__(self):
        """Initialize dialogue service."""
        self.examiner_service = ExaminerService()
        self.session_service = SessionService()
    
    async def process_message(
        self,
        session: Session,
        case: Case,
        candidate_message: str,
        user: User
    ) -> Dict[str, Any]:
        """
        Process a candidate message and generate examiner response.
        
        This method processes a candidate's message, generates an examiner
        response, creates a turn log, updates the session, and enforces
        turn limits.
        
        Args:
            session: Current session
            case: Case being simulated
            candidate_message: Candidate's message
            user_id: User ID (for permission checks)
            
        Returns:
            Dictionary containing:
                - turn_log: TurnLog instance
                - examiner_response: Examiner's response
                - warning: Optional warning message
                - is_complete: Whether session is complete
                - signals: Dictionary of emitted signals
                
        Raises:
            HTTPException: If session is not in progress or turn limit exceeded
        """
        db = get_database()
        
        # Check if session is still in progress
        if session.status.value != "in_progress":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Session is {session.status.value}. Cannot process messages."
            )
        
        # Check turn limit
        if session.turn_count >= session.max_turns:
            # Hard stop - complete session
            await self.session_service.complete_session(session.id, user)
            return {
                "turn_log": None,
                "examiner_response": "You have reached the maximum number of turns. The session has ended.",
                "warning": "You have reached the maximum of 18 turns. The session will end.",
                "is_complete": True,
                "signals": {"turn_limit_reached": True}
            }
        
        # Generate examiner response
        examiner_response = await self.examiner_service.generate_response(
            case=case,
            current_phase=session.current_phase,
            dialogue_history=session.dialogue_history,
            candidate_message=candidate_message,
            disclosed_information=session.disclosed_information
        )
        
        # Create turn log
        turn_number = session.turn_count + 1
        turn_log = TurnLog(
            turn_number=turn_number,
            phase=session.current_phase,
            examiner_message=examiner_response,
            candidate_message=candidate_message,
            timestamp=datetime.utcnow(),
            emitted_signals={},
            heuristic_hits=[]
        )
        
        # Update session turn count
        updated_session = await self.session_service.update_turn_count(
            session.id,
            turn_number,
            user
        )
        
        # Add turn log to session
        session.dialogue_history.append(turn_log.to_dict())
        
        # Update session in database
        await db.sessions.update_one(
            {"_id": ObjectId(session.id)},
            {
                "$set": {
                    "dialogue_history": session.dialogue_history,
                    "turn_count": turn_number,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        # Get turn warning
        warning = self.session_service.get_turn_warning(turn_number)
        
        # Check if session should be completed
        is_complete = turn_number >= session.max_turns
        
        # Emit signals
        signals = {
            "turn_count": turn_number,
            "max_turns": session.max_turns,
        }
        
        if warning:
            signals["turn_warning"] = warning
        
        if is_complete:
            signals["turn_limit_reached"] = True
        
        return {
            "turn_log": turn_log.to_dict(),
            "examiner_response": examiner_response,
            "warning": warning,
            "is_complete": is_complete,
            "signals": signals
        }

