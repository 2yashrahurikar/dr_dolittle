"""
Context Manager Agent: Manages conversation context and token limits

This agent optimizes dialogue history for LLM calls by:
- Summarizing old messages when context gets too long
- Keeping recent messages for immediate context
- Extracting key points from dialogue history
- Providing different context strategies for different agents

Usage:
    agent = ContextManagerAgent(max_tokens=8000)
    optimized_context = await agent.optimize_context(
        dialogue_history=long_history,
        agent_type="examiner",
        strategy="recent"
    )
"""
import logging
from typing import List, Dict, Any, Optional, Literal
from app.services.llm.llm_service import LLMService
from app.core.config import settings

logger = logging.getLogger(__name__)


class ContextManagerAgent:
    """
    Agent for managing conversation context and token limits.
    
    This agent helps prevent token limit issues by optimizing dialogue history
    before sending to LLM. It provides different strategies for different use cases.
    """
    
    def __init__(self, max_tokens: int = 8000):
        """
        Initialize context manager agent.
        
        Args:
            max_tokens: Maximum tokens to use for context (default: 8000)
        """
        self.max_tokens = max_tokens
        self.llm_service = LLMService(temperature=0.0)  # Deterministic for summarization
    
    async def optimize_context(
        self,
        dialogue_history: List[Dict[str, Any]],
        agent_type: str = "examiner",
        strategy: Literal["recent", "summary", "key_points", "full"] = "recent"
    ) -> List[Dict[str, Any]]:
        """
        Optimize dialogue history for LLM context.
        
        Args:
            dialogue_history: Full dialogue history
            agent_type: Type of agent using context ("examiner", "evaluator", etc.)
            strategy: Context strategy:
                - "recent": Keep only most recent N messages
                - "summary": Summarize old messages, keep recent ones
                - "key_points": Extract key points from entire history
                - "full": Return full history (no optimization)
        
        Returns:
            Optimized dialogue history
        """
        if not dialogue_history:
            return []
        
        # If strategy is "full", return everything
        if strategy == "full":
            return dialogue_history
        
        # Estimate tokens (rough: 1 token ≈ 4 characters)
        total_chars = sum(len(str(msg).encode('utf-8')) for msg in dialogue_history)
        estimated_tokens = total_chars // 4
        
        # If under limit, return as-is
        if estimated_tokens < self.max_tokens:
            return dialogue_history
        
        # Apply strategy
        if strategy == "recent":
            return await self._keep_recent(dialogue_history)
        elif strategy == "summary":
            return await self._summarize_old(dialogue_history)
        elif strategy == "key_points":
            return await self._extract_key_points(dialogue_history)
        else:
            # Default to recent
            return await self._keep_recent(dialogue_history)
    
    async def _keep_recent(self, dialogue_history: List[Dict[str, Any]], n: int = 10) -> List[Dict[str, Any]]:
        """
        Keep only the most recent N messages.
        
        Args:
            dialogue_history: Full dialogue history
            n: Number of recent messages to keep (default: 10)
        
        Returns:
            Recent messages only
        """
        return dialogue_history[-n:] if len(dialogue_history) > n else dialogue_history
    
    async def _summarize_old(self, dialogue_history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Summarize old messages, keep recent ones.
        
        Args:
            dialogue_history: Full dialogue history
        
        Returns:
            Summary of old messages + recent messages
        """
        if len(dialogue_history) <= 10:
            return dialogue_history
        
        # Split: old messages (to summarize) and recent messages (to keep)
        old_messages = dialogue_history[:-10]
        recent_messages = dialogue_history[-10:]
        
        # Summarize old messages
        summary = await self._create_summary(old_messages)
        
        # Create summary message
        summary_message = {
            "role": "system",
            "content": f"[Previous conversation summary]: {summary}",
            "timestamp": old_messages[0].get("timestamp") if old_messages else None
        }
        
        return [summary_message] + recent_messages
    
    async def _extract_key_points(self, dialogue_history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract key points from entire dialogue history.
        
        Args:
            dialogue_history: Full dialogue history
        
        Returns:
            Key points extracted from history
        """
        # Use LLM to extract key points
        dialogue_text = self._format_dialogue(dialogue_history)
        
        prompt = f"""
        Extract the key points from this oral boards dialogue. Focus on:
        - Important clinical decisions
        - Information requested
        - Phase transitions
        - Critical responses
        
        Dialogue:
        {dialogue_text}
        
        Provide a concise summary of key points.
        """
        
        try:
            response = await self.llm_service.generate_examiner_response(
                prompt=prompt,
                context={"dialogue_history": []}
            )
            
            return [{
                "role": "system",
                "content": f"[Key points]: {response}",
                "timestamp": dialogue_history[0].get("timestamp") if dialogue_history else None
            }]
        except Exception as e:
            logger.error(f"Error extracting key points: {e}", exc_info=True)
            # Fallback to recent messages
            return await self._keep_recent(dialogue_history)
    
    async def _create_summary(self, messages: List[Dict[str, Any]]) -> str:
        """
        Create summary of messages using LLM.
        
        Args:
            messages: Messages to summarize
        
        Returns:
            Summary text
        """
        dialogue_text = self._format_dialogue(messages)
        
        prompt = f"""
        Summarize this oral boards dialogue conversation. Focus on:
        - What information was requested
        - What decisions were made
        - What phase we're in
        - Key clinical points discussed
        
        Keep it concise (2-3 sentences).
        
        Dialogue:
        {dialogue_text}
        """
        
        try:
            response = await self.llm_service.generate_examiner_response(
                prompt=prompt,
                context={"dialogue_history": []}
            )
            return response
        except Exception as e:
            logger.error(f"Error creating summary: {e}", exc_info=True)
            return "Previous conversation context (summary unavailable)"
    
    def _format_dialogue(self, messages: List[Dict[str, Any]]) -> str:
        """
        Format dialogue history as text.
        
        Args:
            messages: Dialogue messages
        
        Returns:
            Formatted dialogue text
        """
        formatted = []
        for msg in messages:
            role = msg.get("role", "unknown")
            content = msg.get("content", msg.get("candidate_message") or msg.get("examiner_message", ""))
            formatted.append(f"{role}: {content}")
        
        return "\n".join(formatted)
    
    def estimate_tokens(self, text: str) -> int:
        """
        Estimate token count for text.
        
        Args:
            text: Text to estimate
        
        Returns:
            Estimated token count
        """
        # Rough estimate: 1 token ≈ 4 characters
        return len(text.encode('utf-8')) // 4

