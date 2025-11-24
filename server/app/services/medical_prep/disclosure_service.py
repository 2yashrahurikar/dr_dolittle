"""
Disclosure Service: Manage information disclosure in oral boards simulation

This service manages information disclosure based on:
- Phase-based rules (what information is allowed in each phase)
- Already disclosed information (track what has been revealed)
- Disclosure requests from candidates

Usage:
    disclosure_service = DisclosureService()
    result = await disclosure_service.request_information(
        session=session,
        case=case,
        disclosure_type="PE",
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
from bson import ObjectId
from datetime import datetime

logger = logging.getLogger(__name__)


class DisclosureService:
    """Service for managing information disclosure"""
    
    def __init__(self):
        """Initialize disclosure service."""
        from app.utils.medical_prep.disclosure_parser import DisclosureParser
        self.parser = DisclosureParser()
    
    async def request_information(
        self,
        session: Session,
        case: Case,
        disclosure_type: str,
        user: User
    ) -> Dict[str, Any]:
        """
        Request information disclosure.
        
        This method handles a candidate's request for specific information.
        It checks if the information is allowed in the current phase and
        if it has already been disclosed.
        
        Args:
            session: Current session
            case: Case being simulated
            disclosure_type: Type of information requested (e.g., "HPI", "PE", "Labs")
            user: Current user (for permission checks)
            
        Returns:
            Dictionary containing:
                - disclosure_type: Type of information requested
                - information: Disclosed information (if available)
                - message: Response message
                - is_allowed: Whether information is allowed in current phase
                - already_disclosed: Whether information was already disclosed
                
        Raises:
            HTTPException: If session is not in progress or permission denied
        """
        db = get_database()
        
        # Check if session is still in progress
        if session.status.value != "in_progress":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Session is {session.status.value}. Cannot request information."
            )
        
        # Get current phase configuration
        phase_config = self._get_phase_config(case, session.current_phase)
        if not phase_config:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Phase '{session.current_phase}' not found in case"
            )
        
        # Check if disclosure type is allowed in current phase
        allowed_disclosures = phase_config.get("allowed_disclosures", [])
        if disclosure_type not in allowed_disclosures:
            return {
                "disclosure_type": disclosure_type,
                "information": None,
                "message": f"Information type '{disclosure_type}' is not available in the current phase ({session.current_phase}). Available types: {', '.join(allowed_disclosures)}",
                "is_allowed": False,
                "already_disclosed": False
            }
        
        # Check if information has already been disclosed
        if disclosure_type in session.disclosed_information:
            return {
                "disclosure_type": disclosure_type,
                "information": session.disclosed_information[disclosure_type],
                "message": f"Here is the {disclosure_type} information (previously disclosed):",
                "is_allowed": True,
                "already_disclosed": True
            }
        
        # Get information from phase disclosures
        phase_disclosures = phase_config.get("disclosures", {})
        information = phase_disclosures.get(disclosure_type)
        
        if information is None:
            return {
                "disclosure_type": disclosure_type,
                "information": None,
                "message": f"Information type '{disclosure_type}' is not available for this case.",
                "is_allowed": True,
                "already_disclosed": False
            }
        
        # Record disclosure in session
        session.disclosed_information[disclosure_type] = information
        
        # Update session in database
        await db.sessions.update_one(
            {"_id": ObjectId(session.id)},
            {
                "$set": {
                    "disclosed_information": session.disclosed_information,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        return {
            "disclosure_type": disclosure_type,
            "information": information,
            "message": f"Here is the {disclosure_type} information:",
            "is_allowed": True,
            "already_disclosed": False
        }
    
    async def parse_and_request(
        self,
        session: Session,
        case: Case,
        message: str,
        user: User
    ) -> Optional[Dict[str, Any]]:
        """
        Parse message and request information if detected.
        
        This method parses a candidate's message to detect if they are
        requesting information, and if so, processes the request.
        
        Args:
            session: Current session
            case: Case being simulated
            message: Candidate's message
            user: Current user
            
        Returns:
            Disclosure result dictionary or None if no information request detected
        """
        # Get current phase configuration
        phase_config = self._get_phase_config(case, session.current_phase)
        if not phase_config:
            return None
        
        allowed_disclosures = phase_config.get("allowed_disclosures", [])
        if not allowed_disclosures:
            return None
        
        # Parse message to detect disclosure request
        detected_type = await self.parser.parse_request(message, allowed_disclosures)
        
        if not detected_type:
            return None
        
        # Request the information
        return await self.request_information(
            session=session,
            case=case,
            disclosure_type=detected_type,
            user=user
        )
    
    def _get_phase_config(self, case: Case, phase_name: str) -> Optional[Dict[str, Any]]:
        """
        Get phase configuration from case.
        
        Args:
            case: Case object
            phase_name: Phase name to find
            
        Returns:
            Phase configuration dictionary or None if not found
        """
        if not case.phases:
            return None
        
        for phase in case.phases:
            if phase.get("name") == phase_name:
                return phase
        
        return None

