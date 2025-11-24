"""
Examiner Service: LLM integration for examiner role

This service uses the LLMService to generate examiner responses during
the oral boards dialogue. It formats prompts and context for the examiner
role and generates appropriate responses based on the case, phase, and
dialogue history.

Usage:
    examiner_service = ExaminerService()
    response = await examiner_service.generate_response(
        case=case,
        current_phase="Workup",
        dialogue_history=[],
        candidate_message="I'd like to see the physical exam findings."
    )
"""
import logging
from typing import Dict, Any, List, Optional
from google.api_core.exceptions import ResourceExhausted
from app.services.llm.llm_service import LLMService
from app.models.medical_prep.case import Case
from app.models.medical_prep.session import Session

logger = logging.getLogger(__name__)


class ExaminerService:
    """Service for generating examiner responses using LLM"""
    
    def __init__(self, temperature: float = 0.2):
        """
        Initialize examiner service.
        
        Args:
            temperature: Temperature for LLM generation (0.2 for creative but consistent)
        """
        self.llm_service = LLMService(temperature=temperature)
        self.temperature = temperature
    
    async def generate_initial_prompt(
        self,
        case: Case,
        current_phase: str
    ) -> str:
        """
        Generate initial examiner prompt when session starts.
        
        This method generates the examiner's opening prompt to introduce
        the case and invite the candidate to begin.
        
        Args:
            case: Case being simulated
            current_phase: Current phase name (typically "Case Intro")
            
        Returns:
            Initial examiner prompt as string
        """
        try:
            # Get current phase configuration
            phase_config = self._get_phase_config(case, current_phase)
            if not phase_config:
                return f"Welcome. You are presented with the following case: {case.title}. {case.vignette_one_liner}. How would you like to proceed?"
            
            # Build initial prompt
            prompt = self._build_initial_prompt(case, current_phase, phase_config)
            
            # Build context for initial prompt
            context = {
                "case_title": case.title,
                "vignette_one_liner": case.vignette_one_liner,
                "current_phase": current_phase,
                "patient_background": case.background.to_dict() if case.background else {},
            }
            
            # Generate initial prompt using LLM
            response = await self.llm_service.generate_examiner_response(
                prompt=prompt,
                context=context,
                temperature=self.temperature
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating initial examiner prompt: {e}", exc_info=True)
            return f"Welcome. You are presented with the following case: {case.title}. {case.vignette_one_liner}. How would you like to proceed?"
    
    def _build_initial_prompt(
        self,
        case: Case,
        current_phase: str,
        phase_config: Dict[str, Any]
    ) -> str:
        """
        Build initial examiner system prompt for session start.
        
        This method creates a system prompt specifically for the initial
        examiner greeting and case introduction.
        
        Args:
            case: Case being simulated
            current_phase: Current phase name
            phase_config: Phase configuration dictionary
            
        Returns:
            System prompt string for initial examiner greeting
        """
        phase_name = phase_config.get("name", current_phase)
        examiner_prompts = phase_config.get("examiner_prompts", [])
        
        prompt = f"""You are an oral boards examiner for a medical case simulation.

Case: {case.title}
Description: {case.vignette_one_liner}
Specialty: {case.specialty.value}
Difficulty: {case.difficulty.value}

Current Phase: {phase_name}

Your role:
- Act as a professional oral boards examiner
- Introduce the case to the candidate
- Present the initial case scenario
- Invite the candidate to begin their assessment
- Be professional and welcoming

Patient Background:
- Age: {case.background.age}
- Sex: {case.background.sex}
- Comorbidities: {', '.join(case.background.comorbid) if case.background.comorbid else 'None'}
- Allergies: {', '.join(case.background.allergies) if case.background.allergies else 'None'}
- Medications: {', '.join(case.background.meds) if case.background.meds else 'None'}
- Tetanus Status: {case.background.tetanus_status}

Examiner Prompts for this phase:
{chr(10).join(f"- {p}" for p in examiner_prompts) if examiner_prompts else "None"}

Generate an initial greeting and case introduction that:
- Welcomes the candidate
- Introduces the case and patient
- Presents the initial scenario based on the vignette
- Invites the candidate to begin their assessment
- Sets the tone for a professional oral boards examination

Keep the introduction concise but informative. This is the first message the candidate will see.
"""
        return prompt
    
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
        
        This method generates the examiner's response based on the candidate's
        message, case context, current phase, and dialogue history.
        
        Args:
            case: Case being simulated
            current_phase: Current phase name (e.g., "Workup", "Op Plan")
            dialogue_history: List of previous turns in the dialogue
            candidate_message: Candidate's current message
            disclosed_information: Dictionary of disclosed information (optional)
            
        Returns:
            Examiner's response message as string
        """
        try:
            # Get current phase configuration
            phase_config = self._get_phase_config(case, current_phase)
            if not phase_config:
                return "I'm sorry, I don't have information about this phase. Let's continue."
            
            # Build examiner prompt
            prompt = self._build_examiner_prompt(case, current_phase, phase_config)
            
            # Build context
            context = {
                "case_title": case.title,
                "vignette_one_liner": case.vignette_one_liner,
                "current_phase": current_phase,
                "allowed_disclosures": phase_config.get("allowed_disclosures", []),
                "disclosed_info": disclosed_information or {},
                "dialogue_history": dialogue_history,
                "candidate_message": candidate_message,
                "patient_background": case.background.to_dict() if case.background else {},
            }
            
            # Generate response using LLM
            response = await self.llm_service.generate_examiner_response(
                prompt=prompt,
                context=context,
                temperature=self.temperature
            )
            
            return response
            
        except ResourceExhausted as e:
            logger.error(f"Rate limit exceeded when generating examiner response: {e}", exc_info=True)
            return "I apologize, but the system is currently experiencing high demand. Please wait a moment and try again."
        except Exception as e:
            logger.error(f"Error generating examiner response: {e}", exc_info=True)
            return "I apologize, but I'm having trouble processing your request. Could you please rephrase?"
    
    def _get_phase_config(self, case: Case, phase_name: str) -> Optional[Dict[str, Any]]:
        """
        Get phase configuration from case.
        
        Args:
            case: Case object
            phase_name: Phase name to find
            
        Returns:
            Phase configuration dictionary or None if not found
        """
        if not case.phases:
            return None
        
        for phase in case.phases:
            if phase.get("name") == phase_name:
                return phase
        
        return None
    
    def _build_examiner_prompt(
        self,
        case: Case,
        current_phase: str,
        phase_config: Dict[str, Any]
    ) -> str:
        """
        Build examiner system prompt.
        
        This method creates a detailed system prompt for the examiner role,
        including instructions on how to behave, what information to provide,
        and how to guide the candidate through the case.
        
        Args:
            case: Case being simulated
            current_phase: Current phase name
            phase_config: Phase configuration dictionary
            
        Returns:
            System prompt string for examiner
        """
        phase_name = phase_config.get("name", current_phase)
        examiner_prompts = phase_config.get("examiner_prompts", [])
        allowed_disclosures = phase_config.get("allowed_disclosures", [])
        
        prompt = f"""You are an oral boards examiner for a medical case simulation.

Case: {case.title}
Description: {case.vignette_one_liner}
Specialty: {case.specialty.value}
Difficulty: {case.difficulty.value}

Current Phase: {phase_name}

Your role:
- Act as a professional oral boards examiner
- Guide the candidate through the case in a realistic manner
- Provide information when the candidate requests it (if allowed in this phase)
- Ask probing questions to assess the candidate's knowledge
- Transition to the next phase when appropriate
- Be professional but challenging

Phase Instructions:
{self._format_phase_instructions(phase_config)}

Allowed Information Disclosures in this phase:
{', '.join(allowed_disclosures) if allowed_disclosures else 'None'}

Patient Background:
- Age: {case.background.age}
- Sex: {case.background.sex}
- Comorbidities: {', '.join(case.background.comorbid) if case.background.comorbid else 'None'}
- Allergies: {', '.join(case.background.allergies) if case.background.allergies else 'None'}
- Medications: {', '.join(case.background.meds) if case.background.meds else 'None'}
- Tetanus Status: {case.background.tetanus_status}

Examiner Prompts for this phase:
{chr(10).join(f"- {p}" for p in examiner_prompts) if examiner_prompts else "None"}

Guidelines:
1. Respond naturally and conversationally
2. Only provide information that is allowed in the current phase
3. If the candidate requests information not allowed in this phase, guide them appropriately
4. Ask follow-up questions to assess understanding
5. Keep responses concise but informative
6. Maintain the role of an examiner throughout

Generate a response that:
- Addresses the candidate's message
- Provides requested information (if allowed)
- Asks appropriate follow-up questions
- Guides the candidate through the case
"""
        return prompt
    
    def _format_phase_instructions(self, phase_config: Dict[str, Any]) -> str:
        """
        Format phase-specific instructions.
        
        Args:
            phase_config: Phase configuration dictionary
            
        Returns:
            Formatted instructions string
        """
        phase_name = phase_config.get("name", "")
        
        phase_instructions = {
            "Case Intro": "Introduce the case and patient. Provide initial presentation.",
            "Workup": "Guide the candidate through history, physical exam, labs, and imaging. Provide information when requested.",
            "Op Plan": "Discuss the operative plan. Assess the candidate's understanding of the procedure.",
            "Intraop": "Guide through intraoperative management. Provide findings when requested.",
            "Complication": "Present a complication scenario. Assess the candidate's management approach.",
            "Post-op": "Discuss post-operative care and management.",
            "Debrief": "Conclude the case. Provide feedback and discuss key learning points.",
        }
        
        return phase_instructions.get(phase_name, "Guide the candidate through this phase appropriately.")

