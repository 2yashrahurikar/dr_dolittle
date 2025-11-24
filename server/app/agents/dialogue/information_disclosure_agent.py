"""
Information Disclosure Agent: Handles information disclosure requests

This agent wraps the DisclosureService to handle information disclosure
in the agent-based architecture. It manages information requests based on
phase rules and tracks disclosed information.

Usage:
    agent = InformationDisclosureAgent()
    result = await agent.handle_request(
        session=session,
        case=case,
        disclosure_type="PE",
        user=user
    )
"""
import logging
from typing import Dict, Any, Optional
from app.services.medical_prep.disclosure_service import DisclosureService
from app.models.medical_prep.session import Session
from app.models.medical_prep.case import Case
from app.models.user import User

logger = logging.getLogger(__name__)


class InformationDisclosureAgent:
    """Agent for handling information disclosure"""
    
    def __init__(self):
        """Initialize information disclosure agent."""
        self.disclosure_service = DisclosureService()
    
    async def handle_request(
        self,
        session: Session,
        case: Case,
        disclosure_type: str,
        user: User
    ) -> Dict[str, Any]:
        """
        Handle information disclosure request.
        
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
        """
        return await self.disclosure_service.request_information(
            session=session,
            case=case,
            disclosure_type=disclosure_type,
            user=user
        )
    
    async def parse_and_request(
        self,
        session: Session,
        case: Case,
        message: str,
        user: User
    ) -> Optional[Dict[str, Any]]:
        """
        Parse message and request information if detected.
        
        Args:
            session: Current session
            case: Case being simulated
            message: Candidate's message
            user: Current user
            
        Returns:
            Disclosure result dictionary or None if no information request detected
        """
        return await self.disclosure_service.parse_and_request(
            session=session,
            case=case,
            message=message,
            user=user
        )

