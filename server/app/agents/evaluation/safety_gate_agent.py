"""
Safety Gate Agent: Check hard safety gates

This agent wraps the SafetyGateService to provide safety gate checking
in the agent-based architecture.

Usage:
    agent = SafetyGateAgent()
    result = await agent.check_safety_gates(
        case=case,
        session=session,
        heuristic_hits=heuristic_hits
    )
"""
import logging
from typing import List, Dict, Any
from app.services.medical_prep.safety_gate_service import SafetyGateService
from app.models.medical_prep.case import Case
from app.models.medical_prep.session import Session
from app.models.medical_prep.score_report import SafetyGateStatus

logger = logging.getLogger(__name__)


class SafetyGateAgent:
    """Agent for checking hard safety gates"""
    
    def __init__(self):
        """Initialize safety gate agent."""
        self.service = SafetyGateService()
    
    async def check_safety_gates(
        self,
        case: Case,
        session: Session,
        heuristic_hits: List[Dict[str, Any]]
    ) -> SafetyGateStatus:
        """
        Check hard safety gates.
        
        Args:
            case: Case being evaluated
            session: Session to evaluate
            heuristic_hits: List of heuristic check hits
            
        Returns:
            SafetyGateStatus with pass/fail results
        """
        return await self.service.check_safety_gates(
            case=case,
            session=session,
            heuristic_hits=heuristic_hits
        )

