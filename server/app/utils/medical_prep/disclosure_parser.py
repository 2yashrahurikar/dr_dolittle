"""
Disclosure Parser: Parse candidate requests for information disclosure

This utility detects when a candidate is requesting specific information
using a hybrid approach:
1. Keyword matching (fast, deterministic)
2. LLM intent detection (fallback for natural language)

Usage:
    parser = DisclosureParser()
    disclosure_type = await parser.parse_request(
        message="I'd like to see the physical exam findings",
        allowed_types=["HPI", "PE", "Labs", "Imaging"]
    )
"""
import logging
import re
from typing import Optional, List
from app.services.llm.llm_service import LLMService

logger = logging.getLogger(__name__)


class DisclosureParser:
    """Parser for detecting information disclosure requests"""
    
    # Keyword mappings for each disclosure type
    KEYWORD_MAPPINGS = {
        "HPI": [
            "history of present illness", "hpi", "present illness", "chief complaint",
            "patient history", "history", "presenting complaint"
        ],
        "ROS": [
            "review of systems", "ros", "systems review", "system review"
        ],
        "PE": [
            "physical exam", "physical examination", "pe", "exam findings",
            "examination findings", "physical findings", "exam", "examination"
        ],
        "Labs": [
            "labs", "laboratory", "lab results", "lab work", "blood work",
            "lab values", "laboratory results", "test results", "blood tests"
        ],
        "Imaging": [
            "imaging", "x-ray", "xray", "ct", "mri", "ultrasound", "scan",
            "radiology", "imaging studies", "imaging results", "films"
        ],
        "Cultures": [
            "cultures", "culture results", "microbiology", "culture",
            "sensitivity", "organism", "bacteria"
        ],
        "Photos": [
            "photos", "pictures", "images", "photographs", "pics"
        ],
        "OR_Findings": [
            "or findings", "operating room findings", "intraoperative findings",
            "surgical findings", "operative findings", "or findings"
        ],
        "Path": [
            "pathology", "path", "path results", "pathology results", "biopsy"
        ],
    }
    
    def __init__(self):
        """Initialize disclosure parser."""
        self.llm_service = LLMService(temperature=0.0)  # Deterministic for intent detection
    
    async def parse_request(
        self,
        message: str,
        allowed_types: List[str]
    ) -> Optional[str]:
        """
        Parse candidate message to detect information request.
        
        This method uses a hybrid approach:
        1. First tries keyword matching (fast, deterministic)
        2. Falls back to LLM intent detection (for natural language)
        
        Args:
            message: Candidate's message
            allowed_types: List of allowed disclosure types in current phase
            
        Returns:
            Detected disclosure type or None if not detected
        """
        if not message or not allowed_types:
            return None
        
        # Normalize message for matching
        message_lower = message.lower().strip()
        
        # Step 1: Try keyword matching (fast, deterministic)
        detected_type = self._keyword_match(message_lower, allowed_types)
        if detected_type:
            logger.debug(f"Keyword match detected: {detected_type}")
            return detected_type
        
        # Step 2: Fall back to LLM intent detection (for natural language)
        detected_type = await self._llm_intent_detection(message, allowed_types)
        if detected_type:
            logger.debug(f"LLM intent detection: {detected_type}")
            return detected_type
        
        return None
    
    def _keyword_match(self, message: str, allowed_types: List[str]) -> Optional[str]:
        """
        Match message against keywords for disclosure types.
        
        This method performs fast, deterministic keyword matching.
        It checks if any keywords for allowed disclosure types appear in the message.
        
        Args:
            message: Lowercase candidate message
            allowed_types: List of allowed disclosure types
            
        Returns:
            Detected disclosure type or None if no match
        """
        # Check each allowed type
        for disclosure_type in allowed_types:
            if disclosure_type not in self.KEYWORD_MAPPINGS:
                continue
            
            keywords = self.KEYWORD_MAPPINGS[disclosure_type]
            
            # Check if any keyword appears in message
            for keyword in keywords:
                # Use word boundary matching for better accuracy
                pattern = r'\b' + re.escape(keyword) + r'\b'
                if re.search(pattern, message, re.IGNORECASE):
                    return disclosure_type
        
        return None
    
    async def _llm_intent_detection(
        self,
        message: str,
        allowed_types: List[str]
    ) -> Optional[str]:
        """
        Use LLM to detect information request intent.
        
        This method uses LLM to detect if the candidate is requesting
        specific information, even if they don't use exact keywords.
        
        Args:
            message: Candidate's message
            allowed_types: List of allowed disclosure types
            
        Returns:
            Detected disclosure type or None if not detected
        """
        try:
            # Use LLM service's detect_intent method
            detected = await self.llm_service.detect_intent(
                message=message,
                intent_type="information request",
                options=allowed_types
            )
            
            return detected
            
        except Exception as e:
            logger.error(f"Error in LLM intent detection: {e}", exc_info=True)
            return None
    
    def get_keywords_for_type(self, disclosure_type: str) -> List[str]:
        """
        Get keywords for a specific disclosure type.
        
        Args:
            disclosure_type: Disclosure type (e.g., "HPI", "PE", "Labs")
            
        Returns:
            List of keywords for the disclosure type
        """
        return self.KEYWORD_MAPPINGS.get(disclosure_type, [])

