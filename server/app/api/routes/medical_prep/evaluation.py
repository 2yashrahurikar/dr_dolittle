"""
Evaluation Routes for Oral Boards Simulation

These routes handle evaluation operations including:
- Evaluating a completed session
- Getting evaluation results
"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status, Path
from app.api.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.medical_prep.evaluation_schemas import (
    EvaluationResponse,
    ScoreReportResponse,
)
from app.adapters.evaluation_service_adapter import EvaluationServiceAdapter
from app.services.medical_prep.session_service import SessionService
from app.services.medical_prep.case_service import CaseService
from app.core.database import get_database
from bson import ObjectId

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/medical-prep/evaluation", tags=["Oral Boards Evaluation"])


@router.post("/sessions/{session_id}/evaluate", response_model=EvaluationResponse)
async def evaluate_session(
    session_id: str = Path(..., description="Session ID"),
    current_user: User = Depends(get_current_active_user)
):
    """
    Evaluate a completed session.
    
    This endpoint evaluates a completed session and generates a score report.
    It runs heuristic checks, LLM evaluation, safety gate checks, and
    calculates overall scores.
    
    Args:
        session_id: Session ID to evaluate
        current_user: Current authenticated user
        
    Returns:
        Evaluation response with score report
    """
    logger.info(f"Evaluating session {session_id} by user {current_user.id}")
    
    try:
        # Get session
        session = await SessionService.get_session(session_id, current_user)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Check if session is completed
        if session.status.value != "completed":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Session is {session.status.value}. Only completed sessions can be evaluated."
            )
        
        # Get case
        case = await CaseService.get_case(session.case_id, current_user)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        
        # Evaluate session (uses adapter which routes to workflow or old service based on feature flag)
        evaluation_service = EvaluationServiceAdapter()
        score_report = await evaluation_service.evaluate_session(
            case=case,
            session=session,
            user=current_user
        )
        
        # Convert to response schema
        from app.schemas.medical_prep.evaluation_schemas import (
            SafetyGateStatusResponse,
            HeuristicHitResponse,
            FeedbackResponse
        )
        
        return EvaluationResponse(
            score_report_id=score_report.id,
            overall_score=score_report.overall_score,
            by_domain=score_report.by_domain,
            hard_safety_gates=SafetyGateStatusResponse(**score_report.hard_safety_gates.to_dict()),
            heuristic_hits=[HeuristicHitResponse(**hit) for hit in score_report.heuristic_hits],
            feedback=FeedbackResponse(**score_report.feedback.to_dict()),
            evaluated_at=score_report.evaluated_at
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error evaluating session: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to evaluate session: {str(e)}"
        )


@router.get("/sessions/{session_id}/results", response_model=ScoreReportResponse)
async def get_results(
    session_id: str = Path(..., description="Session ID"),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get evaluation results for a session.
    
    This endpoint retrieves the score report for a completed session.
    
    Args:
        session_id: Session ID
        current_user: Current authenticated user
        
    Returns:
        Score report response
    """
    logger.info(f"Getting results for session {session_id} by user {current_user.id}")
    
    try:
        # Get session
        session = await SessionService.get_session(session_id, current_user)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Get score report
        db = get_database()
        report_doc = await db.score_reports.find_one({"session_id": session_id})
        
        if not report_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Score report not found. Session may not have been evaluated yet."
            )
        
        # Convert to ScoreReport model
        from app.models.medical_prep.score_report import ScoreReport
        score_report = ScoreReport.from_dict(report_doc)
        
        # Convert to response schema
        from app.schemas.medical_prep.evaluation_schemas import (
            SafetyGateStatusResponse,
            HeuristicHitResponse,
            FeedbackResponse
        )
        
        return ScoreReportResponse(
            id=score_report.id,
            session_id=score_report.session_id,
            case_id=score_report.case_id,
            user_id=score_report.user_id,
            overall_score=score_report.overall_score,
            by_domain=score_report.by_domain,
            hard_safety_gates=SafetyGateStatusResponse(**score_report.hard_safety_gates.to_dict()),
            heuristic_hits=[HeuristicHitResponse(**hit) for hit in score_report.heuristic_hits],
            feedback=FeedbackResponse(**score_report.feedback.to_dict()),
            evaluated_at=score_report.evaluated_at,
            grading_model_version=score_report.grading_model_version
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting results: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get results: {str(e)}"
        )

