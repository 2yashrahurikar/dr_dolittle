"""
LLM Evaluation Service: Evaluate using LLM judge

This service evaluates candidate performance using an LLM judge. It provides
scores across all domains and detailed feedback.

Usage:
    llm_service = LLMEvaluationService()
    result = await llm_service.evaluate(
        case=case,
        session=session
    )
"""
import logging
import json
import re
from typing import Dict, Any
from app.models.medical_prep.case import Case
from app.models.medical_prep.session import Session
from app.services.llm.llm_service import LLMService

logger = logging.getLogger(__name__)


class LLMEvaluationService:
    """Service for LLM-based evaluation"""
    
    def __init__(self):
        """Initialize LLM evaluation service."""
        self.llm_service = LLMService(temperature=0.0)  # Deterministic for evaluation
    
    async def evaluate(
        self,
        case: Case,
        session: Session
    ) -> Dict[str, Any]:
        """
        Evaluate session using LLM judge.
        
        This method evaluates the candidate's performance across all domains
        using the LLM as a judge. It returns scores and feedback.
        
        Args:
            case: Case being evaluated
            session: Session to evaluate
            
        Returns:
            Dictionary containing:
                - overall_score: Overall score (0-100)
                - by_domain: Dictionary of domain scores
                - feedback: Detailed feedback (strengths, gaps, action_items, critical_errors)
        """
        try:
            # Prepare rubric and golden responses
            rubric_dict = case.rubric.to_dict() if case.rubric else {}
            golden_responses_dict = case.golden_responses.to_dict() if case.golden_responses else {}
            
            # Evaluate using LLM service
            result = await self.llm_service.evaluate_candidate(
                dialogue_history=session.dialogue_history,
                rubric=rubric_dict,
                golden_responses=golden_responses_dict,
                temperature=0.0
            )
            
            # Parse response
            parsed = self._parse_evaluation_response(result.get("raw_response", ""))
            
            return {
                "overall_score": parsed.get("overall_score", 0.0),
                "by_domain": parsed.get("by_domain", {}),
                "feedback": parsed.get("feedback", {
                    "strengths": [],
                    "gaps": [],
                    "action_items": [],
                    "critical_errors": []
                })
            }
            
        except Exception as e:
            logger.error(f"Error in LLM evaluation: {e}", exc_info=True)
            # Return default scores on error
            return {
                "overall_score": 0.0,
                "by_domain": {},
                "feedback": {
                    "strengths": [],
                    "gaps": [],
                    "action_items": [],
                    "critical_errors": []
                }
            }
    
    def _parse_evaluation_response(self, response: str) -> Dict[str, Any]:
        """
        Parse LLM evaluation response.
        
        This method attempts to parse the LLM response to extract scores
        and feedback. It tries JSON parsing first, then falls back to
        regex-based parsing.
        
        Args:
            response: LLM response text
            
        Returns:
            Parsed evaluation result
        """
        # Try JSON parsing first
        try:
            # Look for JSON in response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group())
                return parsed
        except (json.JSONDecodeError, AttributeError):
            pass
        
        # Fall back to regex-based parsing
        overall_score = self._extract_score(response, "overall")
        by_domain = {
            "diagnosis": self._extract_score(response, "diagnosis"),
            "workup": self._extract_score(response, "workup"),
            "op_plan": self._extract_score(response, "op.?plan|operative.?plan"),
            "technique": self._extract_score(response, "technique"),
            "complication": self._extract_score(response, "complication"),
            "postop": self._extract_score(response, "post.?op|postoperative")
        }
        
        # Extract feedback sections
        feedback = {
            "strengths": self._extract_list(response, "strength"),
            "gaps": self._extract_list(response, "gap|improvement|weakness"),
            "action_items": self._extract_list(response, "action.?item|recommendation"),
            "critical_errors": self._extract_list(response, "critical.?error|mistake")
        }
        
        return {
            "overall_score": overall_score,
            "by_domain": by_domain,
            "feedback": feedback
        }
    
    def _extract_score(self, text: str, domain: str) -> float:
        """
        Extract score for a domain from text.
        
        Args:
            text: Text to search
            domain: Domain name pattern
            
        Returns:
            Score (0-100) or 0.0 if not found
        """
        pattern = rf"{domain}.*?(\d+(?:\.\d+)?)"
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                score = float(match.group(1))
                return min(100.0, max(0.0, score))
            except ValueError:
                pass
        return 0.0
    
    def _extract_list(self, text: str, keyword: str) -> list:
        """
        Extract list items from text.
        
        Args:
            text: Text to search
            keyword: Keyword pattern
            
        Returns:
            List of items
        """
        items = []
        pattern = rf"{keyword}.*?:\s*(.*?)(?=\n\n|\n[A-Z]|$)"
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            content = match.group(1)
            # Split by bullet points or newlines
            lines = re.split(r'[-•*]\s*|\n', content)
            items = [line.strip() for line in lines if line.strip()]
        return items[:5]  # Limit to 5 items

