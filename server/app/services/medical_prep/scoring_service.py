"""
Scoring Service: Calculate overall scores

This service calculates overall scores from domain scores using rubric weights.

Usage:
    scoring_service = ScoringService()
    overall_score = scoring_service.calculate_overall_score(
        by_domain=domain_scores,
        rubric=case.rubric
    )
"""
import logging
from typing import Dict, Any
from app.models.medical_prep.case import Case

logger = logging.getLogger(__name__)


class ScoringService:
    """Service for calculating scores"""
    
    def __init__(self):
        """Initialize scoring service."""
        pass
    
    def calculate_overall_score(
        self,
        by_domain: Dict[str, float],
        rubric: Any
    ) -> float:
        """
        Calculate overall score from domain scores.
        
        This method calculates the weighted average of domain scores
        using the rubric weights.
        
        Args:
            by_domain: Dictionary of domain scores (0-100 each)
            rubric: Rubric with domain weights
            
        Returns:
            Overall score (0-100)
        """
        if not rubric or not rubric.weights:
            # No rubric, return average of domain scores
            if not by_domain:
                return 0.0
            return sum(by_domain.values()) / len(by_domain)
        
        # Calculate weighted average
        total_weight = 0.0
        weighted_sum = 0.0
        
        for domain, score in by_domain.items():
            weight = rubric.weights.get(domain, 0.0)
            total_weight += weight
            weighted_sum += score * weight
        
        if total_weight == 0:
            # No weights, return average
            if not by_domain:
                return 0.0
            return sum(by_domain.values()) / len(by_domain)
        
        # Normalize by total weight
        overall_score = weighted_sum / total_weight
        
        # Ensure score is between 0 and 100
        return max(0.0, min(100.0, overall_score))
    
    def normalize_domain_scores(
        self,
        by_domain: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Normalize domain scores to 0-100 range.
        
        Args:
            by_domain: Dictionary of domain scores
            
        Returns:
            Normalized domain scores
        """
        normalized = {}
        for domain, score in by_domain.items():
            normalized[domain] = max(0.0, min(100.0, score))
        return normalized

