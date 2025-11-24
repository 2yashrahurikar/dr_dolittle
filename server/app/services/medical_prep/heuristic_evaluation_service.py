"""
Heuristic Evaluation Service: Evaluate using heuristic checks

This service evaluates candidate responses using pattern-matching heuristic
checks. It runs checks on dialogue history and returns heuristic hits.

Usage:
    heuristic_service = HeuristicEvaluationService()
    hits = await heuristic_service.evaluate(
        case=case,
        session=session
    )
"""
import logging
from typing import List, Dict, Any
from app.models.medical_prep.case import Case
from app.models.medical_prep.session import Session
from app.models.medical_prep.heuristic_check import HeuristicCheck
from app.utils.medical_prep.heuristic_engine import HeuristicEngine
from app.core.database import get_database
from bson import ObjectId

logger = logging.getLogger(__name__)


class HeuristicEvaluationService:
    """Service for heuristic-based evaluation"""
    
    def __init__(self):
        """Initialize heuristic evaluation service."""
        self.engine = HeuristicEngine()
    
    async def evaluate(
        self,
        case: Case,
        session: Session
    ) -> List[Dict[str, Any]]:
        """
        Evaluate session using heuristic checks.
        
        This method runs all heuristic checks for the case against the
        dialogue history and returns a list of hits.
        
        Args:
            case: Case being evaluated
            session: Session to evaluate
            
        Returns:
            List of heuristic hits (checks that matched)
        """
        db = get_database()
        
        # Get heuristic checks for this case
        checks = await self._get_heuristic_checks(case.id)
        
        if not checks:
            logger.debug(f"No heuristic checks found for case {case.id}")
            return []
        
        # Run checks on dialogue history
        hits = await self.engine.run_checks(
            checks=checks,
            dialogue_history=session.dialogue_history,
            current_phase=session.current_phase
        )
        
        return hits
    
    async def _get_heuristic_checks(self, case_id: str) -> List[HeuristicCheck]:
        """
        Get heuristic checks for a case.
        
        Args:
            case_id: Case ID
            
        Returns:
            List of heuristic checks
        """
        db = get_database()
        
        # Query heuristic_checks collection
        checks_docs = await db.heuristic_checks.find({"case_id": case_id}).to_list(length=None)
        
        # Convert to HeuristicCheck objects
        checks = [HeuristicCheck.from_dict(doc) for doc in checks_docs]
        
        return checks

