"""
Heuristic Evaluator Agent: Evaluate using heuristic checks

This agent wraps the HeuristicEvaluationService to provide heuristic-based
evaluation in the agent-based architecture.

Usage:
    agent = HeuristicEvaluatorAgent()
    hits = await agent.evaluate(
        case=case,
        session=session
    )
"""
import logging
from typing import List, Dict, Any
from app.services.medical_prep.heuristic_evaluation_service import HeuristicEvaluationService
from app.models.medical_prep.case import Case
from app.models.medical_prep.session import Session

logger = logging.getLogger(__name__)


class HeuristicEvaluatorAgent:
    """Agent for heuristic-based evaluation"""
    
    def __init__(self):
        """Initialize heuristic evaluator agent."""
        self.service = HeuristicEvaluationService()
    
    async def evaluate(
        self,
        case: Case,
        session: Session
    ) -> List[Dict[str, Any]]:
        """
        Evaluate session using heuristic checks.
        
        Args:
            case: Case being evaluated
            session: Session to evaluate
            
        Returns:
            List of heuristic hits (checks that matched)
        """
        return await self.service.evaluate(
            case=case,
            session=session
        )

