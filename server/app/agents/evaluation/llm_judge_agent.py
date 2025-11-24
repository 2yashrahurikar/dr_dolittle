"""
LLM Judge Agent: Evaluate using LLM judge

This agent wraps the LLMEvaluationService to provide LLM-based evaluation
in the agent-based architecture.

Usage:
    agent = LLMJudgeAgent()
    result = await agent.evaluate(
        case=case,
        session=session
    )
"""
import logging
from typing import Dict, Any
from app.services.medical_prep.llm_evaluation_service import LLMEvaluationService
from app.models.medical_prep.case import Case
from app.models.medical_prep.session import Session

logger = logging.getLogger(__name__)


class LLMJudgeAgent:
    """Agent for LLM-based evaluation"""
    
    def __init__(self):
        """Initialize LLM judge agent."""
        self.service = LLMEvaluationService()
    
    async def evaluate(
        self,
        case: Case,
        session: Session
    ) -> Dict[str, Any]:
        """
        Evaluate session using LLM judge.
        
        Args:
            case: Case being evaluated
            session: Session to evaluate
            
        Returns:
            Dictionary containing:
                - overall_score: Overall score (0-100)
                - by_domain: Dictionary of domain scores
                - feedback: Detailed feedback (strengths, gaps, action_items, critical_errors)
        """
        return await self.service.evaluate(
            case=case,
            session=session
        )

