"""
Dialogue Service Adapter: Routes to workflow or old service

This adapter maintains backward compatibility by routing to either:
- New LangGraph workflow (if feature flag enabled)
- Old DialogueService (if feature flag disabled)

Usage:
    adapter = DialogueServiceAdapter()
    result = await adapter.process_message(
        session=session,
        case=case,
        candidate_message="I'd like to see the physical exam.",
        user=user
    )
"""
import logging
from typing import Dict, Any
from app.core.config import settings
from app.services.medical_prep.dialogue_service import DialogueService
from app.models.medical_prep.session import Session
from app.models.medical_prep.case import Case
from app.models.user import User

logger = logging.getLogger(__name__)


class DialogueServiceAdapter:
    """Adapter that routes to workflow or old service"""
    
    def __init__(self):
        """Initialize adapter"""
        self.old_service = DialogueService()
        self.workflow = None
        
        # Only create workflow if feature flag is enabled
        if settings.USE_LANGGRAPH_WORKFLOWS:
            try:
                from app.workflows.dialogue_workflow import create_dialogue_workflow
                self.workflow = create_dialogue_workflow()
                logger.info("LangGraph dialogue workflow initialized")
            except Exception as e:
                logger.error(f"Error initializing LangGraph workflow: {e}", exc_info=True)
                logger.warning("Falling back to old DialogueService")
                self.workflow = None
    
    async def process_message(
        self,
        session: Session,
        case: Case,
        candidate_message: str,
        user: User
    ) -> Dict[str, Any]:
        """
        Process message using workflow or old service.
        
        Args:
            session: Current session
            case: Case being simulated
            candidate_message: Candidate's message
            user: Current user
            
        Returns:
            Dictionary containing:
                - turn_log: TurnLog dictionary
                - examiner_response: Examiner's response
                - warning: Optional warning message
                - is_complete: Whether session is complete
                - signals: Dictionary of emitted signals
        """
        # Use new workflow if enabled and available
        if settings.USE_LANGGRAPH_WORKFLOWS and self.workflow:
            try:
                return await self._process_with_workflow(
                    session, case, candidate_message, user
                )
            except Exception as e:
                logger.error(f"Error processing with workflow: {e}", exc_info=True)
                logger.warning("Falling back to old DialogueService")
                # Fall back to old service on error
                return await self.old_service.process_message(
                    session, case, candidate_message, user
                )
        else:
            # Use old service
            return await self.old_service.process_message(
                session, case, candidate_message, user
            )
    
    async def _process_with_workflow(
        self,
        session: Session,
        case: Case,
        candidate_message: str,
        user: User
    ) -> Dict[str, Any]:
        """Process using LangGraph workflow"""
        
        # Convert to workflow state
        initial_state = {
            "candidate_message": candidate_message,
            "session": session,
            "case": case,
            "user": user,
            "intent": "",
            "detected_value": None,
            "information_result": None,
            "phase_transition_result": None,
            "examiner_response": "",
            "turn_log": {},
            "warning": None,
            "is_complete": False,
            "signals": {}
        }
        
        # Execute workflow
        result = await self.workflow.ainvoke(initial_state)
        
        # Convert back to old format
        return {
            "turn_log": result.get("turn_log", {}),
            "examiner_response": result.get("examiner_response", ""),
            "warning": result.get("warning"),
            "is_complete": result.get("is_complete", False),
            "signals": result.get("signals", {})
        }

