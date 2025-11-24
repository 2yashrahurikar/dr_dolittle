"""
LangChain-based LLM Service for Oral Boards Simulation

This service provides a model-agnostic abstraction for LLM calls using LangChain.
Supports easy model switching (Gemini Flash 2.5, GPT-4, Claude, etc.) via configuration.

Usage:
    llm_service = LLMService(model_name="gemini-2.0-flash-exp")
    response = await llm_service.generate_examiner_response(prompt, context)
    score = await llm_service.evaluate_candidate(dialogue_history, rubric)
"""
import logging
from typing import Dict, Any, List, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from google.api_core.exceptions import ResourceExhausted
from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    """
    LangChain-based LLM service for easy model switching.
    
    This service abstracts LLM calls through LangChain, allowing easy switching
    between different models (Gemini, GPT-4, Claude) via configuration.
    
    Attributes:
        llm: LangChain LLM instance (currently Gemini Flash 2.5)
        model_name: Name of the LLM model being used
        temperature: Temperature setting for generation
    """
    
    def __init__(
        self,
        model_name: Optional[str] = None,
        temperature: float = 0.2,
        provider: Optional[str] = None
    ):
        """
        Initialize LLM service.
        
        Args:
            model_name: LLM model name (defaults to settings.GEMINI_MODEL)
            temperature: Temperature for generation (0.0 = deterministic, 1.0 = creative)
            provider: LLM provider ("google", "openai", "anthropic") - defaults to settings.LLM_PROVIDER
        """
        self.provider = provider or settings.LLM_PROVIDER.lower()
        self.model_name = model_name or settings.GEMINI_MODEL
        self.temperature = temperature
        
        # Initialize LangChain LLM based on provider
        if self.provider == "google" or self.provider == "gemini":
            # LangChain's ChatGoogleGenerativeAI already has built-in retry logic
            # We'll rely on that and just handle the final exception gracefully
            self.llm = ChatGoogleGenerativeAI(
                model=self.model_name,
                temperature=self.temperature,
                google_api_key=settings.GEMINI_API_KEY,
                # LangChain handles retries automatically with exponential backoff
                # We don't need to add our own retry logic here
            )
            logger.info(f"Initialized LLM service with Gemini model: {self.model_name}")
        else:
            # TODO: Add support for OpenAI and Anthropic via LangChain
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    async def generate_examiner_response(
        self,
        prompt: str,
        context: Dict[str, Any],
        temperature: Optional[float] = None
    ) -> str:
        """
        Generate examiner response for dialogue.
        
        This method generates the examiner's response based on the candidate's
        message and case context. Used during the dialogue flow.
        
        LangChain's ChatGoogleGenerativeAI already has built-in retry logic with
        exponential backoff, so we rely on that and just handle the final exception.
        
        Args:
            prompt: System prompt with instructions for examiner
            context: Context dictionary containing:
                - case_title: Case title
                - current_phase: Current phase name
                - allowed_disclosures: List of allowed disclosure types
                - disclosed_info: Dictionary of disclosed information
                - dialogue_history: List of previous turns
                - candidate_message: Candidate's current message
            temperature: Optional temperature override (defaults to instance temperature)
            
        Returns:
            Examiner's response message as string
            
        Raises:
            ResourceExhausted: If rate limit is exceeded after LangChain's retries
        """
        try:
            # Build messages for LangChain
            messages = [
                SystemMessage(content=prompt),
                HumanMessage(content=self._format_context(context))
            ]
            
            # Use temperature override if provided
            temp = temperature if temperature is not None else self.temperature
            
            # Generate response
            # LangChain will automatically retry on rate limit errors with exponential backoff
            response = await self.llm.ainvoke(messages)
            
            return response.content
            
        except ResourceExhausted as e:
            # LangChain's retry mechanism has already tried multiple times
            # Extract retry delay from error if available
            retry_delay = None
            if hasattr(e, 'retry_delay') and e.retry_delay:
                retry_delay = e.retry_delay.total_seconds()
            elif hasattr(e, 'message') and 'retry_delay' in str(e.message):
                # Try to extract from error message
                import re
                match = re.search(r'retry_delay.*?(\d+\.?\d*)', str(e.message))
                if match:
                    retry_delay = float(match.group(1))
            
            error_msg = (
                f"Rate limit exceeded for model {self.model_name}. "
                f"Please try again later or switch to a different model. "
            )
            if retry_delay:
                error_msg += f"Retry after {retry_delay:.0f} seconds. "
            error_msg += f"Error: {e}"
            
            logger.error(error_msg)
            
            # Suggest switching model if using experimental one
            if "2.0-flash-exp" in self.model_name:
                logger.warning(
                    f"Consider switching to 'gemini-1.5-flash-latest' in config for better free tier quotas. "
                    f"Current model: {self.model_name}"
                )
            
            raise
            
        except Exception as e:
            logger.error(f"Error generating examiner response: {e}", exc_info=True)
            raise
    
    async def evaluate_candidate(
        self,
        dialogue_history: List[Dict[str, Any]],
        rubric: Dict[str, Any],
        golden_responses: Dict[str, Any],
        temperature: float = 0.0
    ) -> Dict[str, Any]:
        """
        Evaluate candidate performance using LLM judge.
        
        This method evaluates the candidate's performance across all domains
        (diagnosis, workup, op_plan, technique, complication, postop) using
        the LLM as a judge. Used for batch evaluation after case completion.
        
        Args:
            dialogue_history: List of all turns in the dialogue
            rubric: Evaluation rubric with domain weights
            golden_responses: Reference answers (pearls and pitfalls)
            temperature: Temperature for evaluation (0.0 for deterministic)
            
        Returns:
            Dictionary containing:
                - overall_score: Overall score (0-100)
                - by_domain: Dictionary of domain scores
                - feedback: Detailed feedback
        """
        try:
            # Format dialogue history
            dialogue_text = self._format_dialogue_history(dialogue_history)
            
            # Build evaluation prompt
            prompt = f"""
            Evaluate the candidate's performance in this oral boards case.
            
            Rubric Weights:
            {self._format_rubric(rubric)}
            
            Golden Responses (Pearls):
            {self._format_list(golden_responses.get('pearls', []))}
            
            Golden Responses (Pitfalls):
            {self._format_list(golden_responses.get('pitfalls', []))}
            
            Dialogue History:
            {dialogue_text}
            
            Provide scores for each domain (0-100) and overall score.
            """
            
            # Create LLM instance with deterministic temperature for evaluation
            eval_llm = ChatGoogleGenerativeAI(
                model=self.model_name,
                temperature=temperature,
                google_api_key=settings.GEMINI_API_KEY
            )
            
            messages = [HumanMessage(content=prompt)]
            response = await eval_llm.ainvoke(messages)
            
            # Parse response (TODO: Implement structured output parsing)
            # For now, return raw response - will need to parse JSON
            return {
                "raw_response": response.content,
                "overall_score": 0.0,  # TODO: Parse from response
                "by_domain": {},  # TODO: Parse from response
                "feedback": ""  # TODO: Parse from response
            }
            
        except Exception as e:
            logger.error(f"Error evaluating candidate: {e}", exc_info=True)
            raise
    
    async def detect_intent(
        self,
        message: str,
        intent_type: str,
        options: List[str]
    ) -> Optional[str]:
        """
        Detect intent from candidate message (e.g., information request, phase transition).
        
        This method uses LLM to detect specific intents from natural language.
        Used for information disclosure parsing and phase transition detection.
        
        Args:
            message: Candidate's message
            intent_type: Type of intent to detect ("info_request", "phase_transition")
            options: List of possible options/values
            
        Returns:
            Detected option value or None if not detected
        """
        try:
            prompt = f"""
            Determine if the candidate is requesting: {intent_type}
            
            Candidate message: "{message}"
            
            Available options: {', '.join(options)}
            
            Respond with the option if detected, or "none" if not detected.
            """
            
            messages = [HumanMessage(content=prompt)]
            response = await self.llm.ainvoke(messages)
            
            detected = response.content.strip().lower()
            
            # Check if detected value is in options
            for option in options:
                if option.lower() in detected or detected in option.lower():
                    return option
            
            return None
            
        except Exception as e:
            logger.error(f"Error detecting intent: {e}", exc_info=True)
            return None
    
    def _format_context(self, context: Dict[str, Any]) -> str:
        """Format context dictionary into prompt string."""
        formatted = f"""
        Case: {context.get('case_title', 'N/A')}
        Current Phase: {context.get('current_phase', 'N/A')}
        Allowed Disclosures: {', '.join(context.get('allowed_disclosures', []))}
        
        Disclosed Information:
        {self._format_dict(context.get('disclosed_info', {}))}
        
        Dialogue History:
        {self._format_dialogue_history(context.get('dialogue_history', []))}
        
        Candidate Message: {context.get('candidate_message', '')}
        """
        return formatted
    
    def _format_dialogue_history(self, dialogue_history: List[Dict[str, Any]]) -> str:
        """Format dialogue history into readable text."""
        if not dialogue_history:
            return "No dialogue history yet."
        
        formatted = []
        for turn in dialogue_history:
            formatted.append(f"Turn {turn.get('turn_number', '?')}:")
            formatted.append(f"  Examiner: {turn.get('examiner_message', '')}")
            formatted.append(f"  Candidate: {turn.get('candidate_message', '')}")
        
        return "\n".join(formatted)
    
    def _format_rubric(self, rubric: Dict[str, Any]) -> str:
        """Format rubric weights into readable text."""
        weights = rubric.get('weights', {})
        formatted = []
        for domain, weight in weights.items():
            formatted.append(f"  - {domain}: {weight}%")
        return "\n".join(formatted)
    
    def _format_list(self, items: List[str]) -> str:
        """Format list into readable text."""
        if not items:
            return "None"
        return "\n".join(f"  - {item}" for item in items)
    
    def _format_dict(self, data: Dict[str, Any]) -> str:
        """Format dictionary into readable text."""
        if not data:
            return "None"
        formatted = []
        for key, value in data.items():
            formatted.append(f"  {key}: {value}")
        return "\n".join(formatted)

