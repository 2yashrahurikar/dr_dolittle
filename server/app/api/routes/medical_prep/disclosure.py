"""
Information Disclosure Routes for Oral Boards Simulation

These routes handle information disclosure operations including:
- Requesting specific information (HPI, PE, Labs, Imaging, etc.)
- Parsing messages to detect information requests
"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status, Path
from app.api.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.medical_prep.dialogue_schemas import (
    InformationRequestRequest,
    InformationRequestResponse,
    ParseInfoRequest,
)
from app.services.medical_prep.disclosure_service import DisclosureService
from app.services.medical_prep.session_service import SessionService
from app.services.medical_prep.case_service import CaseService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/medical-prep/disclosure", tags=["Oral Boards Information Disclosure"])


@router.post("/sessions/{session_id}/request-info", response_model=InformationRequestResponse)
async def request_information(
    session_id: str = Path(..., description="Session ID"),
    request: InformationRequestRequest = ...,
    current_user: User = Depends(get_current_active_user)
):
    """
    Request specific information disclosure.
    
    This endpoint handles a candidate's explicit request for specific information
    (e.g., "I'd like to see the physical exam findings"). It checks if the
    information is allowed in the current phase and discloses it if available.
    
    Args:
        session_id: Session ID
        request: Information request (contains disclosure_type)
        current_user: Current authenticated user
        
    Returns:
        Information request response with disclosed information
    """
    logger.info(f"Requesting information {request.disclosure_type} in session {session_id} by user {current_user.id}")
    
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
        
        # Request information
        disclosure_service = DisclosureService()
        result = await disclosure_service.request_information(
            session=session,
            case=case,
            disclosure_type=request.disclosure_type,
            user=current_user
        )
        
        # Convert to response schema
        return InformationRequestResponse(
            disclosure_type=result["disclosure_type"],
            information=result["information"],
            message=result["message"],
            is_allowed=result["is_allowed"]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error requesting information: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to request information: {str(e)}"
        )


@router.post("/sessions/{session_id}/parse-request", response_model=InformationRequestResponse)
async def parse_and_request_information(
    session_id: str = Path(..., description="Session ID"),
    request: ParseInfoRequest = ...,
    current_user: User = Depends(get_current_active_user)
):
    """
    Parse message and request information if detected.
    
    This endpoint parses a candidate's message to detect if they are requesting
    information, and if so, processes the request automatically.
    
    Args:
        session_id: Session ID
        message: Candidate's message to parse (as request body string)
        current_user: Current authenticated user
        
    Returns:
        Information request response if detected, or error if not detected
    """
    logger.info(f"Parsing information request from message in session {session_id} by user {current_user.id}")
    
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
        
        # Parse and request information
        disclosure_service = DisclosureService()
        result = await disclosure_service.parse_and_request(
            session=session,
            case=case,
            message=request.message,
            user=current_user
        )
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No information request detected in message"
            )
        
        # Convert to response schema
        return InformationRequestResponse(
            disclosure_type=result["disclosure_type"],
            information=result["information"],
            message=result["message"],
            is_allowed=result["is_allowed"]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error parsing information request: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse information request: {str(e)}"
        )

