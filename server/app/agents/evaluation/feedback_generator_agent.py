"""
Feedback Generator Agent: Generate feedback from evaluation results

This agent generates structured feedback from evaluation results, combining
LLM evaluation feedback with golden responses (pearls and pitfalls).

Usage:
    agent = FeedbackGeneratorAgent()
    feedback = await agent.generate_feedback(
        llm_result=llm_result,
        case=case
    )
"""
import logging
from typing import Dict, Any, List
from app.models.medical_prep.case import Case
from app.models.medical_prep.score_report import Feedback

logger = logging.getLogger(__name__)


class FeedbackGeneratorAgent:
    """Agent for generating feedback"""
    
    def __init__(self):
        """Initialize feedback generator agent."""
        pass
    
    def generate_feedback(
        self,
        llm_result: Dict[str, Any],
        case: Case
    ) -> Feedback:
        """
        Generate feedback from evaluation results.
        
        This method combines LLM evaluation feedback with golden responses
        (pearls and pitfalls) from the case to create comprehensive feedback.
        
        Args:
            llm_result: LLM evaluation result containing feedback
            case: Case being evaluated (for golden responses)
            
        Returns:
            Feedback object with structured feedback
        """
        try:
            # Extract feedback from LLM result
            llm_feedback = llm_result.get("feedback", {})
            
            # Get golden responses from case
            pearls = []
            pitfalls = []
            if case.golden_responses:
                pearls = case.golden_responses.pearls or []
                pitfalls = case.golden_responses.pitfalls or []
            
            # Create feedback object
            feedback = Feedback(
                strengths=llm_feedback.get("strengths", []),
                gaps=llm_feedback.get("gaps", []),
                action_items=llm_feedback.get("action_items", []),
                critical_errors=llm_feedback.get("critical_errors", []),
                pearls=pearls,
                pitfalls=pitfalls
            )
            
            return feedback
            
        except Exception as e:
            logger.error(f"Error generating feedback: {e}", exc_info=True)
            # Return default feedback on error
            return Feedback(
                strengths=[],
                gaps=[],
                action_items=[],
                critical_errors=[],
                pearls=[],
                pitfalls=[]
            )
    
    def enhance_feedback(
        self,
        feedback: Feedback,
        domain_scores: Dict[str, float],
        overall_score: float
    ) -> Feedback:
        """
        Enhance feedback with score-based insights.
        
        This method adds score-based insights to the feedback, such as
        highlighting domains that need improvement.
        
        Args:
            feedback: Base feedback object
            domain_scores: Dictionary of domain scores
            overall_score: Overall score
            
        Returns:
            Enhanced feedback object
        """
        try:
            # Identify weak domains (score < 70)
            weak_domains = [
                domain for domain, score in domain_scores.items()
                if score < 70
            ]
            
            # Add domain-specific action items if weak domains exist
            if weak_domains:
                domain_action_items = [
                    f"Focus on improving {domain.replace('_', ' ')} skills"
                    for domain in weak_domains
                ]
                feedback.action_items.extend(domain_action_items)
            
            # Add overall performance insight
            if overall_score < 70:
                if not any("overall" in item.lower() for item in feedback.gaps):
                    feedback.gaps.append("Overall performance needs improvement")
            elif overall_score >= 90:
                if not any("excellent" in item.lower() for item in feedback.strengths):
                    feedback.strengths.append("Excellent overall performance")
            
            return feedback
            
        except Exception as e:
            logger.error(f"Error enhancing feedback: {e}", exc_info=True)
            return feedback

