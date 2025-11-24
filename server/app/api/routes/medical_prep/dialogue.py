"""
Dialogue Routes for Oral Boards Simulation

These routes handle dialogue operations including:
- Sending messages in a session
- Getting dialogue history
- Phase transitions
"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status, Path
from app.api.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.medical_prep.dialogue_schemas import (
    DialogueMessageRequest,
    DialogueMessageResponse,
    PhaseTransitionRequest,
    PhaseTransitionResponse,
)
from app.adapters.dialogue_service_adapter import DialogueServiceAdapter
from app.services.medical_prep.session_service import SessionService
from app.services.medical_prep.case_service import CaseService
from app.services.medical_prep.phase_transition_service import PhaseTransitionService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/medical-prep/dialogue", tags=["Oral Boards Dialogue"])


@router.post("/sessions/{session_id}/message", response_model=DialogueMessageResponse)
async def send_message(
    session_id: str = Path(..., description="Session ID"),
    request: DialogueMessageRequest = ...,
    current_user: User = Depends(get_current_active_user)
):
    """
    Send a message in dialogue.
    
    This endpoint processes a candidate's message, generates an examiner
    response, creates a turn log, and updates the session.
    
    Args:
        session_id: Session ID
        request: Dialogue message request (contains message)
        current_user: Current authenticated user
        
    Returns:
        Dialogue message response with examiner response and turn information
    """
    logger.info(f"Processing message in session {session_id} by user {current_user.id}")
    
    try:
        # Get session
        session = await SessionService.get_session(session_id, current_user)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Get case
        case = await CaseService.get_case(session.case_id, current_user)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        
        # Process message (uses adapter which routes to workflow or old service based on feature flag)
        dialogue_service = DialogueServiceAdapter()
        result = await dialogue_service.process_message(
            session=session,
            case=case,
            candidate_message=request.message,
            user=current_user
        )
        
        # Convert to response schema
        from app.schemas.medical_prep.dialogue_schemas import TurnLogResponse
        
        return DialogueMessageResponse(
            turn_log=TurnLogResponse(**result["turn_log"]) if result["turn_log"] else None,
            examiner_response=result["examiner_response"],
            current_phase=session.current_phase,
            turn_count=result["signals"]["turn_count"],
            max_turns=result["signals"]["max_turns"],
            warning=result.get("warning"),
            is_complete=result["is_complete"],
            signals=result["signals"]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing message: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process message: {str(e)}"
        )


@router.post("/sessions/{session_id}/transition", response_model=PhaseTransitionResponse)
async def transition_phase(
    session_id: str = Path(..., description="Session ID"),
    request: PhaseTransitionRequest = ...,
    current_user: User = Depends(get_current_active_user)
):
    """
    Transition to a specific phase.
    
    This endpoint handles an explicit request to transition to a specific phase.
    It validates the transition and updates the session state.
    
    Args:
        session_id: Session ID
        request: Phase transition request (contains target_phase)
        current_user: Current authenticated user
        
    Returns:
        Phase transition response with transition details
    """
    logger.info(f"Transitioning to phase {request.target_phase} in session {session_id} by user {current_user.id}")
    
    try:
        # Get session
        session = await SessionService.get_session(session_id, current_user)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Get case
        case = await CaseService.get_case(session.case_id, current_user)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        
        # Transition to phase
        transition_service = PhaseTransitionService()
        result = await transition_service.transition_to(
            session=session,
            case=case,
            target_phase=request.target_phase,
            transition_method="explicit",
            user=current_user
        )
        
        # Convert to response schema
        return PhaseTransitionResponse(
            from_phase=result["from_phase"],
            to_phase=result["to_phase"],
            transition_method=result["transition_method"],
            message=result["message"],
            is_successful=result["is_successful"]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error transitioning phase: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to transition phase: {str(e)}"
        )


@router.post("/sessions/{session_id}/transition/next", response_model=PhaseTransitionResponse)
async def transition_to_next_phase(
    session_id: str = Path(..., description="Session ID"),
    current_user: User = Depends(get_current_active_user)
):
    """
    Transition to next phase in sequence.
    
    This endpoint transitions to the next phase in the standard phase order.
    It validates the transition and updates the session state.
    
    Args:
        session_id: Session ID
        current_user: Current authenticated user
        
    Returns:
        Phase transition response with transition details
    """
    logger.info(f"Transitioning to next phase in session {session_id} by user {current_user.id}")
    
    try:
        # Get session
        session = await SessionService.get_session(session_id, current_user)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Get case
        case = await CaseService.get_case(session.case_id, current_user)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        
        # Transition to next phase
        transition_service = PhaseTransitionService()
        result = await transition_service.transition_to_next(
            session=session,
            case=case,
            user=current_user
        )
        
        # Convert to response schema
        return PhaseTransitionResponse(
            from_phase=result["from_phase"],
            to_phase=result["to_phase"],
            transition_method=result["transition_method"],
            message=result["message"],
            is_successful=result["is_successful"]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error transitioning to next phase: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to transition to next phase: {str(e)}"
        )

