"""
Session Management Routes for Oral Boards Simulation

These routes handle session management operations including:
- Starting a new session for a case
- Getting session details
- Getting dialogue history
"""
import logging
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Path
from app.api.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.medical_prep.session_schemas import (
    SessionResponse,
    SessionStartRequest,
    SessionStartResponse,
)
from app.services.medical_prep.session_service import SessionService
from app.services.medical_prep.case_service import CaseService
from app.services.medical_prep.examiner_service import ExaminerService
from app.schemas.medical_prep.case_schemas import ScenarioGenerationRequest

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/medical-prep/sessions", tags=["Oral Boards Sessions"])


@router.get("/cases/{case_id}/initial-prompt")
async def get_initial_prompt(
    case_id: str = Path(..., description="Case ID"),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get initial examiner prompt for a case.
    
    This endpoint generates and returns the initial examiner welcome message
    for a case. This can be called when starting a session to ensure the
    initial prompt is always displayed.
    
    Args:
        case_id: Case ID
        current_user: Current authenticated user
        
    Returns:
        Initial examiner prompt message
    """
    try:
        # Get case
        case = await CaseService.get_case(case_id, current_user)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        
        # Get first phase name
        first_phase = "Case Intro"
        if case.phases and len(case.phases) > 0:
            first_phase = case.phases[0].get("name", "Case Intro")
        
        # Generate initial prompt
        examiner_service = ExaminerService()
        initial_prompt = await examiner_service.generate_initial_prompt(
            case=case,
            current_phase=first_phase
        )
        
        return {
            "case_id": case_id,
            "initial_prompt": initial_prompt,
            "phase": first_phase
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting initial prompt: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get initial prompt: {str(e)}"
        )


@router.post("/start", response_model=SessionStartResponse, status_code=status.HTTP_201_CREATED)
async def start_session(
    request: SessionStartRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    Start a new session for a case.
    
    This endpoint creates a new session for a candidate to attempt a case.
    It initializes the session with the first phase (Case Intro) and sets
    up the initial state.
    
    Args:
        request: Session start request (contains case_id)
        current_user: Current authenticated user
        
    Returns:
        Created session
    """
    logger.info(f"Starting session for case {request.case_id} by user {current_user.id}")
    
    try:
        session = await SessionService.start_session(request.case_id, current_user)
        
        # Convert to response schema
        from app.schemas.medical_prep.session_schemas import (
            PhaseTransitionResponse,
        )
        
        return SessionStartResponse(
            session=SessionResponse(
                id=session.id,
                user_id=session.user_id,
                case_id=session.case_id,
                current_phase=session.current_phase,
                phase_history=session.phase_history,
                turn_count=session.turn_count,
                max_turns=session.max_turns,
                dialogue_history=session.dialogue_history,
                disclosed_information=session.disclosed_information,
                started_at=session.started_at,
                completed_at=session.completed_at,
                time_spent=session.time_spent,
                status=session.status,
                score_report_id=session.score_report_id,
                evaluation_status=session.evaluation_status,
            ),
            message="Session started successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting session: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start session: {str(e)}"
        )


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str = Path(..., description="Session ID"),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get session by ID.
    
    This endpoint retrieves a session by its ID. Only the session owner
    or admin can access a session.
    
    Args:
        session_id: Session ID
        current_user: Current authenticated user
        
    Returns:
        Session details
    """
    try:
        session = await SessionService.get_session(session_id, current_user)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Convert to response schema
        return SessionResponse(
            id=session.id,
            user_id=session.user_id,
            case_id=session.case_id,
            current_phase=session.current_phase,
            phase_history=session.phase_history,
            turn_count=session.turn_count,
            max_turns=session.max_turns,
            dialogue_history=session.dialogue_history,
            disclosed_information=session.disclosed_information,
            started_at=session.started_at,
            completed_at=session.completed_at,
            time_spent=session.time_spent,
            status=session.status,
            score_report_id=session.score_report_id,
            evaluation_status=session.evaluation_status,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get session: {str(e)}"
        )


@router.get("/{session_id}/dialogue", response_model=dict)
async def get_dialogue_history(
    session_id: str = Path(..., description="Session ID"),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get dialogue history for a session.
    
    This endpoint retrieves the dialogue history (all turns) for a session.
    Only the session owner or admin can access the dialogue history.
    
    Args:
        session_id: Session ID
        current_user: Current authenticated user
        
    Returns:
        Dialogue history (list of turn logs)
    """
    try:
        session = await SessionService.get_session(session_id, current_user)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        return {
            "session_id": session.id,
            "dialogue_history": session.dialogue_history,
            "turn_count": session.turn_count,
            "max_turns": session.max_turns,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting dialogue history: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get dialogue history: {str(e)}"
        )


@router.post("/{session_id}/complete", response_model=SessionResponse)
async def complete_session(
    session_id: str = Path(..., description="Session ID"),
    current_user: User = Depends(get_current_active_user)
):
    """
    Complete a session.
    
    This endpoint marks a session as completed and records the completion time.
    It also automatically triggers evaluation in the background.
    
    Args:
        session_id: Session ID
        current_user: Current authenticated user
    
    Returns:
        Updated session
    """
    logger.info(f"Completing session {session_id} by user {current_user.id}")
    
    try:
        session = await SessionService.complete_session(session_id, current_user)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Convert to response schema
        return SessionResponse(
            id=session.id,
            user_id=session.user_id,
            case_id=session.case_id,
            current_phase=session.current_phase,
            phase_history=session.phase_history,
            turn_count=session.turn_count,
            max_turns=session.max_turns,
            dialogue_history=session.dialogue_history,
            disclosed_information=session.disclosed_information,
            started_at=session.started_at,
            completed_at=session.completed_at,
            time_spent=session.time_spent,
            status=session.status,
            score_report_id=session.score_report_id,
            evaluation_status=session.evaluation_status,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error completing session: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to complete session: {str(e)}"
        )


@router.get("/{session_id}/evaluation/status")
async def get_evaluation_status(
    session_id: str = Path(..., description="Session ID"),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get evaluation status for a session.
    
    This endpoint returns the current evaluation status, allowing the frontend
    to poll for evaluation completion. Use this to show "Grading in progress"
    messages and automatically display results when ready.
    
    Args:
        session_id: Session ID
        current_user: Current authenticated user
    
    Returns:
        Evaluation status information:
        {
            "status": "pending" | "evaluating" | "completed" | "failed",
            "score_report_id": str | null,
            "message": str  # Human-readable status message
        }
    """
    try:
        session = await SessionService.get_session(session_id, current_user)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Map status to human-readable message
        status_messages = {
            "pending": "Evaluation pending",
            "evaluating": "Grading in progress...",
            "completed": "Evaluation completed",
            "failed": "Evaluation failed"
        }
        
        return {
            "session_id": session.id,
            "status": session.evaluation_status.value if session.evaluation_status else "pending",
            "score_report_id": session.score_report_id,
            "message": status_messages.get(
                session.evaluation_status.value if session.evaluation_status else "pending",
                "Unknown status"
            )
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting evaluation status: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get evaluation status: {str(e)}"
        )


@router.post("/generate-and-start", response_model=SessionStartResponse, status_code=status.HTTP_201_CREATED)
async def generate_and_start_test(
    request: ScenarioGenerationRequest = None,
    current_user: User = Depends(get_current_active_user)
):
    """
    Generate a random test case and immediately start a session for it.
    
    This endpoint generates a random medical case using LLM (optionally based on
    specialty and difficulty), saves it temporarily, and starts a session for it.
    The case is marked as unpublished and can be used for practice.
    
    Args:
        request: Optional request with specialty and difficulty preferences
        current_user: Current authenticated user
        
    Returns:
        Created session for the generated case
    """
    logger.info(f"Generating random test and starting session for user {current_user.id}")
    
    try:
        # Generate a random scenario first
        from app.services.medical_prep.llm_case_generator_service import LLMCaseGeneratorService
        generator_service = LLMCaseGeneratorService()
        
        # Generate scenario
        specialty = request.specialty.value if request and request.specialty else None
        difficulty = request.difficulty.value if request and request.difficulty else None
        
        generated_scenario = await generator_service.generate_scenario(
            specialty=specialty,
            difficulty=difficulty
        )
        
        # Generate full case from scenario
        generated_case = await generator_service.generate_case_from_scenario(
            scenario=generated_scenario,
            specialty=specialty,
            difficulty=difficulty or "Intermediate",
            user_id=str(current_user.id)
        )
        
        # Mark case as unpublished (practice/test case)
        generated_case.is_published = False
        generated_case.metadata = {
            "is_generated_test": True,
            "is_practice_case": True,
            "generated_at": datetime.utcnow().isoformat()
        }
        
        # Save case to database (use save_practice_case to allow all users)
        case = await CaseService.save_practice_case(generated_case, current_user)
        
        logger.info(f"Generated case: {case.title} (ID: {case.id})")
        
        # Start session for the generated case
        session = await SessionService.start_session(case.id, current_user)
        
        logger.info(f"Started session {session.id} for generated case {case.id}")
        
        # Convert to response schema
        return SessionStartResponse(
            session=SessionResponse(
                id=session.id,
                user_id=session.user_id,
                case_id=session.case_id,
                current_phase=session.current_phase,
                phase_history=session.phase_history,
                turn_count=session.turn_count,
                max_turns=session.max_turns,
                dialogue_history=session.dialogue_history,
                disclosed_information=session.disclosed_information,
                started_at=session.started_at,
                completed_at=session.completed_at,
                time_spent=session.time_spent,
                status=session.status,
                score_report_id=session.score_report_id,
                evaluation_status=session.evaluation_status,
            ),
            case_title=case.title,
            case_vignette=case.vignette_one_liner
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating and starting test: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate and start test: {str(e)}"
        )

