"""
Completion Detector Agent: Automatically detects when a case is complete

This agent uses LLM to check if a candidate has:
- Covered all required phases adequately
- Demonstrated adequate medical management
- Completed all necessary steps

Usage:
    agent = CompletionDetectorAgent()
    completion = await agent.check_completion(
        session=session,
        case=case
    )
"""
import logging
from typing import Any, Dict, List, Optional

from app.models.medical_prep.case import Case
from app.models.medical_prep.session import Session
from app.services.llm.llm_service import LLMService

logger = logging.getLogger(__name__)


class CompletionDetectorAgent:
    """
    Agent for detecting when a case session should be auto-completed.
    
    This agent analyzes the dialogue to determine if the candidate has
    adequately covered all required steps and phases.
    """
    
    def __init__(self):
        """Initialize completion detector agent"""
        self.llm_service = LLMService(temperature=0.0)  # Deterministic for detection
    
    async def check_completion(
        self,
        session: Session,
        case: Case
    ) -> Dict[str, Any]:
        """
        Check if session should be auto-completed.
        
        Args:
            session: Current session
            case: Case being simulated
        
        Returns:
            Dictionary with completion status:
            {
                "is_complete": bool,
                "reason": str,  # "all_phases_covered", "adequate_management", "turn_limit", etc.
                "missing_requirements": List[str],  # What's still missing
                "confidence": float,  # Confidence score (0-1)
                "recommendation": str  # Recommendation message
            }
        """
        # Check turn limit first
        if session.turn_count >= session.max_turns:
            return {
                "is_complete": True,
                "reason": "turn_limit_reached",
                "missing_requirements": [],
                "confidence": 1.0,
                "recommendation": "Maximum number of turns reached."
            }
        
        # Check if all phases have been visited
        phases_covered = self._get_phases_covered(session, case)
        all_phases = [p.get("name") if isinstance(p, dict) else p.name for p in (case.phases or [])]
        missing_phases = [p for p in all_phases if p not in phases_covered]
        
        # If all phases covered, check for adequate management
        if not missing_phases:
            adequate_management = await self._check_adequate_management(session, case)
            
            if adequate_management["is_adequate"]:
                return {
                    "is_complete": True,
                    "reason": "all_phases_covered_and_adequate_management",
                    "missing_requirements": [],
                    "confidence": adequate_management.get("confidence", 0.8),
                    "recommendation": "All phases covered with adequate medical management."
                }
            else:
                return {
                    "is_complete": False,
                    "reason": "phases_covered_but_management_inadequate",
                    "missing_requirements": adequate_management.get("gaps", []),
                    "confidence": 0.5,
                    "recommendation": "All phases covered, but management could be improved."
                }
        
        # If phases missing, check if current phase is adequately covered
        current_phase_adequate = await self._check_phase_adequacy(session, case)
        
        if current_phase_adequate["is_adequate"] and len(phases_covered) >= 4:
            # If at least 4 phases covered and current phase is adequate, might be complete
            return {
                "is_complete": False,
                "reason": "some_phases_missing",
                "missing_requirements": missing_phases,
                "confidence": 0.6,
                "recommendation": f"Consider covering remaining phases: {', '.join(missing_phases)}"
            }
        
        return {
            "is_complete": False,
            "reason": "incomplete",
            "missing_requirements": missing_phases + current_phase_adequate.get("gaps", []),
            "confidence": 0.3,
            "recommendation": "Continue with case discussion."
        }
    
    def _get_phases_covered(self, session: Session, case: Case) -> List[str]:
        """
        Get list of phases that have been visited.
        
        Args:
            session: Current session
            case: Case being simulated
        
        Returns:
            List of phase names that have been visited
        """
        phases_covered = set()
        
        # Add current phase
        if session.current_phase:
            phases_covered.add(session.current_phase)
        
        # Add phases from transitions
        if session.phase_history:
            for transition in session.phase_history:
                from_phase = transition.get("from_phase")
                to_phase = transition.get("to_phase")
                if from_phase:
                    phases_covered.add(from_phase)
                if to_phase:
                    phases_covered.add(to_phase)
        
        # Check dialogue history for phase mentions
        if session.dialogue_history:
            for turn in session.dialogue_history:
                phase = turn.get("phase")
                if phase:
                    phases_covered.add(phase)
        
        return list(phases_covered)
    
    async def _check_adequate_management(self, session: Session, case: Case) -> Dict[str, Any]:
        """
        Check if candidate has demonstrated adequate medical management.
        
        Args:
            session: Current session
            case: Case being simulated
        
        Returns:
            Dictionary with adequacy check results
        """
        # Format dialogue history
        dialogue_text = self._format_dialogue_history(session.dialogue_history)
        
        # Get case requirements
        case_requirements = self._get_case_requirements(case)
        
        prompt = f"""
        Evaluate if the candidate has demonstrated adequate medical management in this oral boards case.
        
        Case: {case.title}
        Requirements: {case_requirements}
        
        Dialogue History:
        {dialogue_text}
        
        Check if the candidate has:
        1. Addressed the main clinical problem appropriately
        2. Requested appropriate information/workup
        3. Made reasonable clinical decisions
        4. Handled complications (if any) appropriately
        5. Discussed post-operative care
        
        Respond with JSON:
        {{
            "is_adequate": true/false,
            "confidence": 0.0-1.0,
            "gaps": ["gap1", "gap2"],
            "strengths": ["strength1", "strength2"]
        }}
        """
        
        try:
            response = await self.llm_service.generate_examiner_response(
                prompt=prompt,
                context={"dialogue_history": []}
            )
            
            # Try to parse JSON response
            import json
            import re

            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result
            
            # Fallback: simple check
            if "adequate" in response.lower() or "good" in response.lower():
                return {
                    "is_adequate": True,
                    "confidence": 0.7,
                    "gaps": [],
                    "strengths": ["Adequate management demonstrated"]
                }
            
            return {
                "is_adequate": False,
                "confidence": 0.5,
                "gaps": ["Management could be improved"],
                "strengths": []
            }
            
        except Exception as e:
            logger.error(f"Error checking adequate management: {e}", exc_info=True)
            # Conservative: don't auto-complete if check fails
            return {
                "is_adequate": False,
                "confidence": 0.3,
                "gaps": ["Unable to verify adequacy"],
                "strengths": []
            }
    
    async def _check_phase_adequacy(self, session: Session, case: Case) -> Dict[str, Any]:
        """
        Check if current phase has been adequately covered.
        
        Args:
            session: Current session
            case: Case being simulated
        
        Returns:
            Dictionary with phase adequacy check
        """
        current_phase = session.current_phase
        if not current_phase:
            return {
                "is_adequate": False,
                "gaps": ["No current phase"]
            }
        
        # Get phase-specific dialogue
        phase_dialogue = [
            turn for turn in (session.dialogue_history or [])
            if turn.get("phase") == current_phase
        ]
        
        if not phase_dialogue:
            return {
                "is_adequate": False,
                "gaps": [f"No discussion in {current_phase} phase"]
            }
        
        # Simple check: if we have multiple turns in this phase, it's probably adequate
        if len(phase_dialogue) >= 3:
            return {
                "is_adequate": True,
                "gaps": []
            }
        
        return {
            "is_adequate": False,
            "gaps": [f"{current_phase} phase needs more discussion"]
        }
    
    def _get_case_requirements(self, case: Case) -> str:
        """
        Get case requirements as text.
        
        Args:
            case: Case object
        
        Returns:
            Requirements text
        """
        requirements = []
        
        if case.vignette_one_liner:
            requirements.append(f"Case: {case.vignette_one_liner}")
        
        if case.phases:
            phase_names = [p.get("name") if isinstance(p, dict) else p.name for p in case.phases]
            requirements.append(f"Phases: {', '.join(phase_names)}")
        
        return "\n".join(requirements)
    
    def _format_dialogue_history(self, dialogue_history: List[Dict[str, Any]]) -> str:
        """
        Format dialogue history as text.
        
        Args:
            dialogue_history: Dialogue history
        
        Returns:
            Formatted dialogue text
        """
        if not dialogue_history:
            return "No dialogue history."
        
        formatted = []
        for turn in dialogue_history:
            turn_num = turn.get("turn_number", "?")
            phase = turn.get("phase", "Unknown")
            candidate_msg = turn.get("candidate_message", "")
            examiner_msg = turn.get("examiner_message", "")
            
            formatted.append(f"Turn {turn_num} ({phase}):")
            if candidate_msg:
                formatted.append(f"  Candidate: {candidate_msg}")
            if examiner_msg:
                formatted.append(f"  Examiner: {examiner_msg}")
        
        return "\n".join(formatted)

