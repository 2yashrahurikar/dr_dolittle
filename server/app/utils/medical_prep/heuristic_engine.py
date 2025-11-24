"""
Heuristic Engine: Run heuristic checks on dialogue

This utility runs heuristic checks (pattern matching) on candidate responses
to detect specific patterns, safety gates, and key actions.

Usage:
    engine = HeuristicEngine()
    hits = await engine.run_checks(
        checks=heuristic_checks,
        dialogue_history=dialogue_history,
        current_phase="Workup"
    )
"""
import logging
import re
from typing import List, Dict, Any, Optional
from app.models.medical_prep.heuristic_check import HeuristicCheck, HeuristicCheckType

logger = logging.getLogger(__name__)


class HeuristicEngine:
    """Engine for running heuristic checks"""
    
    def __init__(self):
        """Initialize heuristic engine."""
        pass
    
    async def run_checks(
        self,
        checks: List[HeuristicCheck],
        dialogue_history: List[Dict[str, Any]],
        current_phase: str
    ) -> List[Dict[str, Any]]:
        """
        Run heuristic checks on dialogue history.
        
        This method runs all heuristic checks against the dialogue history
        and returns a list of hits (checks that matched).
        
        Args:
            checks: List of heuristic checks to run
            dialogue_history: List of dialogue turns
            current_phase: Current phase name
            
        Returns:
            List of heuristic hits (checks that matched)
        """
        hits = []
        
        for check in checks:
            # Skip checks not for current phase
            if check.phase and check.phase != current_phase:
                continue
            
            # Run check on dialogue history
            hit = await self._run_check(check, dialogue_history, current_phase)
            if hit:
                hits.append(hit)
        
        return hits
    
    async def _run_check(
        self,
        check: HeuristicCheck,
        dialogue_history: List[Dict[str, Any]],
        current_phase: str
    ) -> Optional[Dict[str, Any]]:
        """
        Run a single heuristic check.
        
        Args:
            check: Heuristic check to run
            dialogue_history: List of dialogue turns
            current_phase: Current phase name
            
        Returns:
            Hit dictionary if check matched, None otherwise
        """
        # Get candidate messages from dialogue history
        candidate_messages = [
            turn.get("candidate_message", "")
            for turn in dialogue_history
            if turn.get("candidate_message")
        ]
        
        if not candidate_messages:
            return None
        
        # Check within_turns limit
        if check.within_turns:
            candidate_messages = candidate_messages[-check.within_turns:]
        
        # Combine all candidate messages
        combined_text = " ".join(candidate_messages).lower()
        
        # Run check based on type
        matched = False
        
        if check.check_type == HeuristicCheckType.REGEX:
            matched = self._check_regex(check.pattern, combined_text)
        elif check.check_type == HeuristicCheckType.NEGATIVE_REGEX:
            matched = not self._check_regex(check.pattern, combined_text)
        elif check.check_type == HeuristicCheckType.ANY_OF:
            matched = self._check_any_of(check.values, combined_text)
        elif check.check_type == HeuristicCheckType.INCLUDES:
            matched = self._check_includes(check.values, combined_text)
        
        if not matched:
            return None
        
        # Check condition if present
        if check.condition:
            if not self._check_condition(check.condition, dialogue_history):
                return None
        
        # Return hit
        return {
            "check_id": check.id or "",
            "turn_number": len(dialogue_history),
            "phase": current_phase,
            "description": check.description,
            "safety_gate": check.safety_gate
        }
    
    def _check_regex(self, pattern: Optional[str], text: str) -> bool:
        """
        Check if regex pattern matches text.
        
        Args:
            pattern: Regex pattern
            text: Text to check
            
        Returns:
            True if pattern matches, False otherwise
        """
        if not pattern:
            return False
        
        try:
            return bool(re.search(pattern, text, re.IGNORECASE))
        except re.error:
            logger.error(f"Invalid regex pattern: {pattern}")
            return False
    
    def _check_any_of(self, values: List[str], text: str) -> bool:
        """
        Check if any value in list is found in text.
        
        Args:
            values: List of values to check
            text: Text to check
            
        Returns:
            True if any value found, False otherwise
        """
        if not values:
            return False
        
        for value in values:
            if value.lower() in text:
                return True
        
        return False
    
    def _check_includes(self, values: List[str], text: str) -> bool:
        """
        Check if all values in list are found in text.
        
        Args:
            values: List of values to check
            text: Text to check
            
        Returns:
            True if all values found, False otherwise
        """
        if not values:
            return False
        
        for value in values:
            if value.lower() not in text:
                return False
        
        return True
    
    def _check_condition(self, condition: str, dialogue_history: List[Dict[str, Any]]) -> bool:
        """
        Check conditional condition.
        
        This is a simple condition checker. For more complex conditions,
        we might need a more sophisticated evaluation engine.
        
        Args:
            condition: Conditional expression (e.g., "if tetanus_status != 'up_to_date'")
            dialogue_history: Dialogue history for context
            
        Returns:
            True if condition is met, False otherwise
        """
        # Simple condition checking - can be extended
        # For now, return True (conditions are optional)
        # TODO: Implement proper condition evaluation
        return True

