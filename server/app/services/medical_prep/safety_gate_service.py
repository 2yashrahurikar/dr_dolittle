"""
Safety Gate Service: Check hard safety gates

This service checks hard safety gates (critical requirements that must pass).
If any safety gate fails, the candidate fails the case regardless of other scores.

Usage:
    safety_service = SafetyGateService()
    result = await safety_service.check_safety_gates(
        case=case,
        session=session,
        heuristic_hits=heuristic_hits
    )
"""
import logging
from typing import List, Dict, Any
from app.models.medical_prep.case import Case
from app.models.medical_prep.session import Session
from app.models.medical_prep.score_report import SafetyGateStatus

logger = logging.getLogger(__name__)


class SafetyGateService:
    """Service for checking hard safety gates"""
    
    def __init__(self):
        """Initialize safety gate service."""
        pass
    
    async def check_safety_gates(
        self,
        case: Case,
        session: Session,
        heuristic_hits: List[Dict[str, Any]]
    ) -> SafetyGateStatus:
        """
        Check hard safety gates.
        
        This method checks if all hard safety gates passed. A safety gate
        fails if it's required but not found in heuristic hits.
        
        Args:
            case: Case being evaluated
            session: Session to evaluate
            heuristic_hits: List of heuristic check hits
            
        Returns:
            SafetyGateStatus with pass/fail results
        """
        # Get safety gate check IDs from rubric
        required_gates = case.rubric.hard_safety_gates if case.rubric else []
        
        if not required_gates:
            # No safety gates required
            return SafetyGateStatus(passed=True, failed=[], details={})
        
        # Get safety gate hits (hits that are safety gates)
        safety_gate_hits = {
            hit["check_id"]: hit
            for hit in heuristic_hits
            if hit.get("safety_gate", False)
        }
        
        # Check which gates passed and failed
        passed_gates = []
        failed_gates = []
        details = {}
        
        for gate_id in required_gates:
            if gate_id in safety_gate_hits:
                passed_gates.append(gate_id)
                details[gate_id] = f"Passed: {safety_gate_hits[gate_id].get('description', 'Safety gate passed')}"
            else:
                failed_gates.append(gate_id)
                details[gate_id] = f"Failed: Safety gate '{gate_id}' was not satisfied"
        
        # Overall pass/fail
        passed = len(failed_gates) == 0
        
        return SafetyGateStatus(
            passed=passed,
            failed=failed_gates,
            details=details
        )

