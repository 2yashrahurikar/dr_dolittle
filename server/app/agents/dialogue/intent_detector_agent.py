"""
Intent Detector Agent: Detects candidate intent from messages

This agent detects various intents from candidate messages:
- Information requests (HPI, PE, Labs, Imaging, etc.)
- Phase transition requests
- Regular responses

Usage:
    agent = IntentDetectorAgent()
    intent = await agent.detect(
        message="I'd like to see the physical exam findings",
        current_phase="Workup",
        allowed_disclosures=["PE", "Labs", "Imaging"]
    )
"""
import logging
from typing import Dict, Any, List, Optional
from app.services.llm.llm_service import LLMService
from app.utils.medical_prep.disclosure_parser import DisclosureParser
from app.utils.medical_prep.phase_transition_detector import PhaseTransitionDetector

logger = logging.getLogger(__name__)


class IntentDetectorAgent:
    """Agent for detecting candidate intent"""
    
    def __init__(self):
        """Initialize intent detector agent."""
        self.llm_service = LLMService(temperature=0.0)  # Deterministic for intent detection
        self.disclosure_parser = DisclosureParser()
        self.phase_transition_detector = PhaseTransitionDetector()
    
    async def detect(
        self,
        message: str,
        current_phase: str,
        allowed_disclosures: List[str],
        available_phases: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Detect intent from candidate message.
        
        Enhanced with better logging and confidence scoring.
        
        Args:
            message: Candidate's message
            current_phase: Current phase name
            allowed_disclosures: List of allowed disclosure types in current phase
            available_phases: List of available phases (for phase transition detection)
            
        Returns:
            Dictionary containing:
                - intent_type: "information_request", "phase_transition", or "regular_response"
                - detected_value: Detected disclosure type or phase name (if applicable)
                - confidence: Confidence score (0.0-1.0)
        """
        logger.debug(f"Detecting intent for message: '{message[:50]}...' in phase: {current_phase}")
        try:
            # First, check for information request
            if allowed_disclosures:
                detected_disclosure = await self.disclosure_parser.parse_request(
                    message=message,
                    allowed_types=allowed_disclosures
                )
                
                if detected_disclosure:
                    return {
                        "intent_type": "information_request",
                        "detected_value": detected_disclosure,
                        "confidence": 0.9  # High confidence for detected disclosure
                    }
            
            # Then, check for phase transition
            if available_phases:
                detected_phase = await self.phase_transition_detector.detect_transition(
                    message=message,
                    current_phase=current_phase,
                    available_phases=available_phases
                )
                
                if detected_phase:
                    return {
                        "intent_type": "phase_transition",
                        "detected_value": detected_phase,
                        "confidence": 0.8  # Medium-high confidence for phase transition
                    }
            
            # Default to regular response
            return {
                "intent_type": "regular_response",
                "detected_value": None,
                "confidence": 1.0
            }
            
        except Exception as e:
            logger.error(f"Error detecting intent: {e}", exc_info=True)
            # Default to regular response on error
            return {
                "intent_type": "regular_response",
                "detected_value": None,
                "confidence": 0.5
            }
    
    async def detect_information_request(
        self,
        message: str,
        allowed_disclosures: List[str]
    ) -> Optional[str]:
        """
        Detect if message is requesting information.
        
        Args:
            message: Candidate's message
            allowed_disclosures: List of allowed disclosure types
            
        Returns:
            Detected disclosure type or None
        """
        if not allowed_disclosures:
            return None
        
        return await self.disclosure_parser.parse_request(
            message=message,
            allowed_types=allowed_disclosures
        )
    
    async def detect_phase_transition(
        self,
        message: str,
        current_phase: str,
        available_phases: List[str]
    ) -> Optional[str]:
        """
        Detect if message is requesting phase transition.
        
        Args:
            message: Candidate's message
            current_phase: Current phase name
            available_phases: List of available phases
            
        Returns:
            Detected phase name or None
        """
        if not available_phases:
            return None
        
        return await self.phase_transition_detector.detect_transition(
            message=message,
            current_phase=current_phase,
            available_phases=available_phases
        )

