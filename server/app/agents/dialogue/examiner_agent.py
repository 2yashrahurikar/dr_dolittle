"""
Examiner Agent: Generates examiner responses during dialogue

This agent wraps the ExaminerService to provide examiner response generation
in the agent-based architecture. It maintains the same interface as the service
for backward compatibility.

Usage:
    agent = ExaminerAgent()
    response = await agent.generate_response(
        case=case,
        current_phase="Workup",
        dialogue_history=[],
        candidate_message="I'd like to see the physical exam."
    )
"""
import logging
from typing import Any, Dict, List, Optional

from app.models.medical_prep.case import Case
from app.services.medical_prep.examiner_service import ExaminerService

logger = logging.getLogger(__name__)


class ExaminerAgent:
    """Agent for generating examiner responses"""
    
    def __init__(self, temperature: float = 0.2):
        """
        Initialize examiner agent.
        
        Args:
            temperature: Temperature for LLM generation (0.2 for creative but consistent)
        """
        self.examiner_service = ExaminerService(temperature=temperature)
        self.temperature = temperature
    
    async def generate_initial_prompt(
        self,
        case: Case,
        current_phase: str
    ) -> str:
        """
        Generate initial examiner prompt when session starts.
        
        Args:
            case: Case being simulated
            current_phase: Current phase name (typically "Case Intro")
            
        Returns:
            Initial examiner prompt as string
        """
        return await self.examiner_service.generate_initial_prompt(
            case=case,
            current_phase=current_phase
        )
    
    async def generate_response(
        self,
        case: Case,
        current_phase: str,
        dialogue_history: List[Dict[str, Any]],
        candidate_message: str,
        disclosed_information: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Generate examiner response for dialogue.
        
        Args:
            case: Case being simulated
            current_phase: Current phase name (e.g., "Workup", "Op Plan")
            dialogue_history: List of previous turns in the dialogue
            candidate_message: Candidate's current message
            disclosed_information: Dictionary of disclosed information (optional)
            
        Returns:
            Examiner's response message as string
        """
        return await self.examiner_service.generate_response(
            case=case,
            current_phase=current_phase,
            dialogue_history=dialogue_history,
            candidate_message=candidate_message,
            disclosed_information=disclosed_information
        )

