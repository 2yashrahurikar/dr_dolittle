"""
LLM service for generating chat responses with RAG
"""
import logging
from typing import List, Dict, Any, Optional
from openai import OpenAI
from app.core.config import settings
from app.rag.rag_service import RAGService
from app.rag.gemini_service import GeminiService

logger = logging.getLogger(__name__)


class LLMService:
    """Service for generating LLM responses"""
    
    def __init__(self):
        """Initialize LLM service"""
        self.provider = settings.LLM_PROVIDER.lower()
        self.rag_service = RAGService()
        
        if self.provider == "gemini":
            self.gemini_service = GeminiService()
            self.openai_client = None
        elif self.provider == "openai":
            if not settings.OPENAI_API_KEY:
                logger.warning("OpenAI API key not set. LLM will not work.")
                self.openai_client = None
            else:
                self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
            self.gemini_service = None
        else:
            logger.warning(f"Unknown provider {self.provider}, defaulting to OpenAI")
            if settings.OPENAI_API_KEY:
                self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
            else:
                self.openai_client = None
            self.gemini_service = None
    
    async def generate_response(
        self,
        user_message: str,
        conversation_history: List[Dict[str, str]],
        use_rag: bool = True,
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate AI response with optional RAG
        
        Args:
            user_message: User's message
            conversation_history: List of previous messages
            use_rag: Whether to use RAG for context
            user_id: Optional user ID for RAG filtering
            
        Returns:
            Dict with 'content' and 'sources'
        """
        if self.provider == "gemini":
            if not self.gemini_service or not self.gemini_service.client:
                return {
                    'content': 'LLM service is not configured. Please set GEMINI_API_KEY.',
                    'sources': []
                }
        else:
            if not self.openai_client:
                return {
                    'content': 'LLM service is not configured. Please set OPENAI_API_KEY.',
                    'sources': []
                }
        
        try:
            # Retrieve relevant context if RAG is enabled
            context_chunks = []
            sources = []
            
            if use_rag:
                try:
                    context_chunks = await self.rag_service.retrieve_relevant_context(
                        query=user_message,
                        user_id=user_id,
                        limit=5
                    )
                    
                    # Format context
                    context_text = "\n\n".join([
                        f"[{i+1}] {chunk['text']}"
                        for i, chunk in enumerate(context_chunks)
                    ])
                    
                    # Extract sources
                    sources = [
                        {
                            'title': chunk['metadata'].get('source', 'Unknown'),
                            'chunk_index': chunk['metadata'].get('chunk_index', 0),
                            'score': chunk.get('score', 0)
                        }
                        for chunk in context_chunks
                    ]
                    
                except Exception as e:
                    logger.warning(f"RAG retrieval failed: {e}. Proceeding without context.")
                    context_chunks = []
            
            # Build system prompt
            system_prompt = """You are a helpful medical assistant. 
Provide accurate, evidence-based responses. If you use information from sources, cite them appropriately.
Be concise but thorough."""
            
            if context_chunks:
                system_prompt += f"\n\nUse the following context to inform your response:\n{context_text}"
            
            # Build messages for LLM
            messages = [{"role": "system", "content": system_prompt}]
            
            # Add conversation history
            for msg in conversation_history[-10:]:  # Last 10 messages for context
                messages.append({
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", "")
                })
            
            # Add current user message
            messages.append({"role": "user", "content": user_message})
            
            # Generate response based on provider
            if self.provider == "gemini":
                content = await self.gemini_service.generate_chat_response(
                    messages=messages[1:],  # Skip system prompt for Gemini (handled separately)
                    system_prompt=messages[0]['content'] if messages[0]['role'] == 'system' else None
                )
            else:
                response = self.openai_client.chat.completions.create(
                    model=settings.OPENAI_MODEL,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=1000
                )
                content = response.choices[0].message.content
            
            logger.info(f"Generated response using {self.provider} (with {len(context_chunks)} context chunks)")
            
            return {
                'content': content,
                'sources': sources
            }
            
        except Exception as e:
            logger.error(f"Error generating LLM response: {e}", exc_info=True)
            return {
                'content': f'Sorry, I encountered an error: {str(e)}',
                'sources': []
            }

