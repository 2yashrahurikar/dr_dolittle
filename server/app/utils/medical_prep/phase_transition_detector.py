"""
Phase Transition Detector: Detect phase transition intent from candidate messages

This utility detects when a candidate wants to transition to the next phase
using a hybrid approach:
1. Explicit signal detection (keywords like "next phase", "move on", etc.)
2. NLP detection (LLM-based intent detection)

Usage:
    detector = PhaseTransitionDetector()
    detected_phase = await detector.detect_transition(
        message="I'm ready to move to the operative plan",
        current_phase="Workup",
        available_phases=["Op Plan", "Intraop", "Post-op"]
    )
"""
import logging
from typing import Optional, List
from app.services.llm.llm_service import LLMService

logger = logging.getLogger(__name__)


class PhaseTransitionDetector:
    """Detector for phase transition intent"""
    
    # Explicit transition keywords
    TRANSITION_KEYWORDS = [
        "next phase",
        "move on",
        "move to",
        "proceed to",
        "go to",
        "transition to",
        "ready for",
        "let's move",
        "can we move",
        "should we move",
        "proceed",
        "continue",
        "next",
        "advance",
        "progress"
    ]
    
    # Phase-specific transition keywords
    PHASE_TRANSITION_KEYWORDS = {
        "Op Plan": [
            "operative plan", "op plan", "surgical plan", "operation plan",
            "plan surgery", "surgical approach", "operative approach"
        ],
        "Intraop": [
            "intraoperative", "intraop", "during surgery", "in the or",
            "operating room", "surgical procedure", "during operation"
        ],
        "Post-op": [
            "post-operative", "postop", "post op", "after surgery",
            "postoperative care", "recovery", "post-surgical"
        ],
        "Debrief": [
            "debrief", "wrap up", "summary", "conclusion", "final thoughts"
        ],
        "Complication": [
            "complication", "problem", "issue", "what if", "what happens if"
        ]
    }
    
    def __init__(self):
        """Initialize phase transition detector."""
        self.llm_service = LLMService(temperature=0.0)  # Deterministic for intent detection
    
    async def detect_transition(
        self,
        message: str,
        current_phase: str,
        available_phases: List[str]
    ) -> Optional[str]:
        """
        Detect phase transition intent from message.
        
        This method uses a hybrid approach:
        1. First tries explicit signal detection (fast, deterministic)
        2. Falls back to NLP detection (for natural language)
        
        Args:
            message: Candidate's message
            current_phase: Current phase name
            available_phases: List of available phase names
            
        Returns:
            Detected target phase name or None if no transition detected
        """
        if not message or not available_phases:
            return None
        
        # Normalize message for matching
        message_lower = message.lower().strip()
        
        # Step 1: Try explicit signal detection (fast, deterministic)
        detected_phase = self._explicit_signal_detection(
            message_lower,
            current_phase,
            available_phases
        )
        if detected_phase:
            logger.debug(f"Explicit signal detected: {detected_phase}")
            return detected_phase
        
        # Step 2: Fall back to NLP detection (for natural language)
        detected_phase = await self._nlp_detection(
            message,
            current_phase,
            available_phases
        )
        if detected_phase:
            logger.debug(f"NLP detection: {detected_phase}")
            return detected_phase
        
        return None
    
    def _explicit_signal_detection(
        self,
        message: str,
        current_phase: str,
        available_phases: List[str]
    ) -> Optional[str]:
        """
        Detect explicit transition signals.
        
        This method checks for explicit keywords that indicate a phase transition.
        It looks for general transition keywords and phase-specific keywords.
        
        Args:
            message: Lowercase candidate message
            current_phase: Current phase name
            available_phases: List of available phase names
            
        Returns:
            Detected target phase name or None if no signal detected
        """
        # Check for general transition keywords
        has_transition_keyword = any(
            keyword in message for keyword in self.TRANSITION_KEYWORDS
        )
        
        if not has_transition_keyword:
            return None
        
        # Check for phase-specific keywords
        for phase_name in available_phases:
            if phase_name == current_phase:
                continue  # Skip current phase
            
            phase_keywords = self.PHASE_TRANSITION_KEYWORDS.get(phase_name, [])
            if any(keyword in message for keyword in phase_keywords):
                return phase_name
        
        # If general transition keyword found but no specific phase,
        # return next phase in sequence
        # This will be handled by the state machine
        return None
    
    async def _nlp_detection(
        self,
        message: str,
        current_phase: str,
        available_phases: List[str]
    ) -> Optional[str]:
        """
        Use LLM to detect phase transition intent.
        
        This method uses LLM to detect if the candidate wants to transition
        to a specific phase, even if they don't use exact keywords.
        
        Args:
            message: Candidate's message
            current_phase: Current phase name
            available_phases: List of available phase names
            
        Returns:
            Detected target phase name or None if not detected
        """
        try:
            # Build prompt for LLM
            prompt = f"""
            Determine if the candidate wants to transition to a different phase.
            
            Current phase: {current_phase}
            Available phases: {', '.join(available_phases)}
            
            Candidate message: "{message}"
            
            If the candidate wants to transition to a specific phase, respond with the phase name.
            If they want to move to the next phase, respond with "next".
            If no transition is intended, respond with "none".
            
            Respond with only the phase name, "next", or "none".
            """
            
            # Use LLM service's detect_intent method
            options = available_phases + ["next", "none"]
            detected = await self.llm_service.detect_intent(
                message=prompt,
                intent_type="phase transition",
                options=options
            )
            
            if detected and detected != "none":
                if detected == "next":
                    # Return None - let state machine determine next phase
                    return None
                return detected
            
            return None
            
        except Exception as e:
            logger.error(f"Error in NLP phase transition detection: {e}", exc_info=True)
            return None
    
    def get_transition_keywords(self) -> List[str]:
        """
        Get list of transition keywords.
        
        Returns:
            List of transition keywords
        """
        return self.TRANSITION_KEYWORDS.copy()
    
    def get_phase_keywords(self, phase_name: str) -> List[str]:
        """
        Get keywords for a specific phase.
        
        Args:
            phase_name: Phase name
            
        Returns:
            List of keywords for the phase
        """
        return self.PHASE_TRANSITION_KEYWORDS.get(phase_name, [])

