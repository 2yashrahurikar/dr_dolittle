"""
Phase Readiness Agent: Evaluates if current phase is ready for transition

This agent evaluates whether the candidate has adequately covered the current
phase and determines if the examiner should transition to the next phase.

Usage:
    agent = PhaseReadinessAgent()
    readiness = await agent.evaluate_readiness(
        session=session,
        case=case,
        current_phase="Workup",
        dialogue_history=session.dialogue_history
    )
"""
import logging
from typing import Dict, Any, List, Optional
from app.models.medical_prep.session import Session
from app.models.medical_prep.case import Case
from app.services.llm.llm_service import LLMService
from app.utils.medical_prep.phase_state_machine import PhaseStateMachine

logger = logging.getLogger(__name__)


class PhaseReadinessAgent:
    """Agent for evaluating phase readiness and transition decisions"""
    
    # Minimum turns per phase (heuristic)
    MIN_TURNS_BY_PHASE = {
        "Case Intro": 1,
        "Workup": 3,
        "Op Plan": 2,
        "Intraop": 2,
        "Complication": 2,
        "Post-op": 2,
        "Debrief": 2
    }
    
    def __init__(self):
        """Initialize phase readiness agent."""
        self.llm_service = LLMService(temperature=0.0)  # Deterministic for evaluation
    
    async def evaluate_readiness(
        self,
        session: Session,
        case: Case,
        current_phase: str,
        dialogue_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Evaluate if current phase is ready for transition.
        
        This method uses a combination of heuristics and LLM evaluation
        to determine if the candidate has adequately covered the current phase.
        
        Args:
            session: Current session
            case: Case being simulated
            current_phase: Current phase name
            dialogue_history: List of dialogue turns
            
        Returns:
            Dictionary containing:
                - is_ready: bool, True if phase is ready for transition
                - confidence: float, Confidence score (0.0-1.0)
                - reason: str, Explanation for readiness decision
                - next_phase: str | None, Next phase name if ready
        """
        # Get phase configuration
        state_machine = PhaseStateMachine(case=case, session=session)
        phase_config = state_machine.get_phase_config(current_phase)
        
        if not phase_config:
            return {
                "is_ready": False,
                "confidence": 0.0,
                "reason": f"Phase configuration not found for {current_phase}",
                "next_phase": None
            }
        
        # Check if examiner_determined is allowed in phase rules
        phase_rules = phase_config.get("phase_rules", {})
        transition_on = phase_rules.get("transition_on", [])
        
        if "examiner_determined" not in transition_on:
            # Examiner-driven transitions not allowed for this phase
            return {
                "is_ready": False,
                "confidence": 0.0,
                "reason": f"Examiner-driven transitions not allowed for {current_phase}",
                "next_phase": None
            }
        
        # Get phase-specific dialogue turns
        phase_turns = [
            turn for turn in dialogue_history
            if turn.get("phase") == current_phase
        ]
        
        # Heuristic checks
        heuristic_result = self._heuristic_readiness_check(
            current_phase=current_phase,
            phase_turns=phase_turns,
            phase_config=phase_config
        )
        
        # If heuristic says not ready, return early
        if not heuristic_result["is_ready"]:
            return {
                **heuristic_result,
                "next_phase": None
            }
        
        # LLM-based evaluation for quality assessment
        llm_result = await self._llm_readiness_evaluation(
            session=session,
            case=case,
            current_phase=current_phase,
            phase_turns=phase_turns,
            phase_config=phase_config
        )
        
        # Combine heuristic and LLM results
        # Both must agree for high confidence
        if heuristic_result["is_ready"] and llm_result["is_ready"]:
            next_phase = state_machine.get_next_phase()
            return {
                "is_ready": True,
                "confidence": min(heuristic_result["confidence"], llm_result["confidence"]),
                "reason": f"Heuristic and LLM both indicate readiness. {llm_result['reason']}",
                "next_phase": next_phase
            }
        elif heuristic_result["is_ready"]:
            # Heuristic says ready but LLM says not ready - use lower confidence
            return {
                "is_ready": True,
                "confidence": 0.6,  # Lower confidence
                "reason": f"Minimum requirements met, but LLM suggests more discussion needed. {llm_result['reason']}",
                "next_phase": state_machine.get_next_phase()
            }
        else:
            return {
                "is_ready": False,
                "confidence": max(heuristic_result["confidence"], llm_result["confidence"]),
                "reason": f"Not ready: {heuristic_result['reason']}",
                "next_phase": None
            }
    
    def _heuristic_readiness_check(
        self,
        current_phase: str,
        phase_turns: List[Dict[str, Any]],
        phase_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Heuristic checks for phase readiness.
        
        Checks:
        - Minimum turn count
        - Phase-specific requirements (if any)
        - Max turns limit (if set)
        
        Args:
            current_phase: Current phase name
            phase_turns: List of turns in current phase
            phase_config: Phase configuration
            
        Returns:
            Readiness result dictionary
        """
        turn_count = len(phase_turns)
        min_turns = self.MIN_TURNS_BY_PHASE.get(current_phase, 2)
        
        # Check minimum turns
        if turn_count < min_turns:
            return {
                "is_ready": False,
                "confidence": 0.3,
                "reason": f"Only {turn_count} turn(s) in {current_phase}. Minimum {min_turns} required."
            }
        
        # Check max turns limit (if set)
        phase_rules = phase_config.get("phase_rules", {})
        max_turns = phase_rules.get("max_turns")
        if max_turns and turn_count >= max_turns:
            return {
                "is_ready": True,
                "confidence": 0.9,
                "reason": f"Reached maximum turns ({max_turns}) for {current_phase}."
            }
        
        # Phase-specific checks
        if current_phase == "Workup":
            # Check if candidate has requested key information
            candidate_messages = [
                turn.get("candidate_message", "").lower()
                for turn in phase_turns
            ]
            has_info_requests = any(
                any(keyword in msg for keyword in ["physical exam", "labs", "imaging", "cultures", "x-ray", "ct"])
                for msg in candidate_messages
            )
            if not has_info_requests and turn_count < 5:
                return {
                    "is_ready": False,
                    "confidence": 0.4,
                    "reason": "Candidate hasn't requested key workup information yet."
                }
        
        # Default: ready if minimum turns met
        return {
            "is_ready": True,
            "confidence": 0.7,
            "reason": f"Minimum requirements met ({turn_count} turns in {current_phase})."
        }
    
    async def _llm_readiness_evaluation(
        self,
        session: Session,
        case: Case,
        current_phase: str,
        phase_turns: List[Dict[str, Any]],
        phase_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Use LLM to evaluate phase readiness based on quality of discussion.
        
        Args:
            session: Current session
            case: Case being simulated
            current_phase: Current phase name
            phase_turns: List of turns in current phase
            phase_config: Phase configuration
            
        Returns:
            Readiness result dictionary
        """
        if not phase_turns:
            return {
                "is_ready": False,
                "confidence": 0.0,
                "reason": "No dialogue in current phase"
            }
        
        # Format dialogue for LLM
        dialogue_text = self._format_phase_dialogue(phase_turns)
        
        # Get phase-specific requirements
        examiner_prompts = phase_config.get("examiner_prompts", [])
        allowed_disclosures = phase_config.get("allowed_disclosures", [])
        
        prompt = f"""
        Evaluate if the candidate has adequately covered the {current_phase} phase in this oral boards case.
        
        Case: {case.title}
        Current Phase: {current_phase}
        
        Phase Objectives:
        {chr(10).join(f"- {p}" for p in examiner_prompts) if examiner_prompts else "Guide candidate through this phase"}
        
        Allowed Information in this Phase:
        {', '.join(allowed_disclosures) if allowed_disclosures else 'None'}
        
        Dialogue in {current_phase} Phase:
        {dialogue_text}
        
        Evaluate if:
        1. The candidate has addressed the key objectives for this phase
        2. The discussion has sufficient depth and quality
        3. The candidate is ready to move to the next phase
        
        Respond with JSON:
        {{
            "is_ready": true/false,
            "confidence": 0.0-1.0,
            "reason": "Brief explanation"
        }}
        """
        
        try:
            response = await self.llm_service.generate_text(prompt)
            
            # Parse JSON response
            import json
            import re
            
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                if "is_ready" in result and "confidence" in result and "reason" in result:
                    return {
                        "is_ready": bool(result["is_ready"]),
                        "confidence": float(result.get("confidence", 0.5)),
                        "reason": str(result.get("reason", "LLM evaluation"))
                    }
            
            # Fallback: parse from text
            if "is_ready" in response.lower() and "true" in response.lower():
                return {
                    "is_ready": True,
                    "confidence": 0.6,
                    "reason": "LLM indicates readiness"
                }
            
            return {
                "is_ready": False,
                "confidence": 0.5,
                "reason": "LLM suggests more discussion needed"
            }
            
        except Exception as e:
            logger.error(f"Error in LLM readiness evaluation: {e}", exc_info=True)
            # Conservative: don't transition if evaluation fails
            return {
                "is_ready": False,
                "confidence": 0.3,
                "reason": f"Evaluation error: {str(e)}"
            }
    
    def _format_phase_dialogue(self, phase_turns: List[Dict[str, Any]]) -> str:
        """Format phase dialogue turns for LLM input."""
        formatted = []
        for turn in phase_turns:
            turn_num = turn.get("turn_number", 0)
            examiner_msg = turn.get("examiner_message", "")
            candidate_msg = turn.get("candidate_message", "")
            
            formatted.append(f"Turn {turn_num}:")
            if examiner_msg:
                formatted.append(f"  Examiner: {examiner_msg}")
            if candidate_msg:
                formatted.append(f"  Candidate: {candidate_msg}")
        
        return "\n".join(formatted)

