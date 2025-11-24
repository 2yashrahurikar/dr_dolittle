"""
Gemini API service for LLM and embeddings
"""
import logging
from typing import List, Dict, Any, Optional
import google.generativeai as genai
from app.core.config import settings

logger = logging.getLogger(__name__)


class GeminiService:
    """Service for Gemini API (LLM and embeddings)"""
    
    def __init__(self):
        """Initialize Gemini service"""
        if not settings.GEMINI_API_KEY:
            logger.warning("Gemini API key not set. Gemini will not work.")
            self.client = None
        else:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.client = genai
            logger.info("Gemini service initialized")
    
    async def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text using Gemini
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        if not self.client:
            raise ValueError("Gemini API key not configured")
        
        try:
            result = genai.embed_content(
                model=settings.GEMINI_EMBEDDING_MODEL,
                content=text,
                task_type="retrieval_document"
            )
            
            return result['embedding']
            
        except Exception as e:
            logger.error(f"Error generating Gemini embedding: {e}", exc_info=True)
            raise
    
    async def generate_embeddings_batch(
        self,
        texts: List[str],
        batch_size: int = 100
    ) -> List[List[float]]:
        """
        Generate embeddings for multiple texts in batches
        
        Args:
            texts: List of texts to embed
            batch_size: Number of texts per batch
            
        Returns:
            List of embedding vectors
        """
        if not self.client:
            raise ValueError("Gemini API key not configured")
        
        all_embeddings = []
        
        try:
            # Process in batches
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                
                # Gemini can handle batch embeddings
                result = genai.embed_content(
                    model=settings.GEMINI_EMBEDDING_MODEL,
                    content=batch,
                    task_type="retrieval_document"
                )
                
                # Handle single or batch response
                if isinstance(result['embedding'][0], list):
                    batch_embeddings = result['embedding']
                else:
                    batch_embeddings = [result['embedding']]
                
                all_embeddings.extend(batch_embeddings)
                logger.debug(f"Generated Gemini embeddings for batch {i//batch_size + 1}")
            
            logger.info(f"Generated {len(all_embeddings)} Gemini embeddings")
            return all_embeddings
            
        except Exception as e:
            logger.error(f"Error generating batch Gemini embeddings: {e}", exc_info=True)
            raise
    
    async def generate_chat_response(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Generate chat response using Gemini
        
        Args:
            messages: List of messages with 'role' and 'content'
            system_prompt: Optional system prompt
            
        Returns:
            Generated response text
        """
        if not self.client:
            raise ValueError("Gemini API key not configured")
        
        try:
            # Try multiple model names in order of preference
            # Latest models from https://ai.google.dev/gemini-api/docs/models
            # Priority: Latest stable models first, then experimental, then older versions
            model_names = [
                settings.GEMINI_MODEL,
                "gemini-1.5-flash-latest",  # Latest stable flash model
                "gemini-1.5-pro-latest",    # Latest stable pro model
                "gemini-2.0-flash-exp",     # Latest experimental flash
                "gemini-1.5-flash",         # Specific version fallback
                "gemini-1.5-pro",           # Specific version fallback
                "gemini-1.0-pro-latest",    # Older but stable
                "gemini-1.0-pro",           # Legacy model
            ]
            
            model = None
            model_name_used = None
            last_error = None
            response = None
            
            # Try different models - note that initialization doesn't verify existence,
            # so we'll try to use the model and catch errors during actual usage
            # Try different approaches based on model version
            for attempt, model_name in enumerate(model_names):
                try:
                    # Initialize model
                    model = genai.GenerativeModel(model_name)
                    model_name_used = model_name
                    logger.info(f"Attempting to use Gemini model: {model_name}")
                    
                    model_name_lower = model_name.lower()
                    
                    # Build the prompt/message
                    if "1.5" in model_name_lower or "1.0" in model_name_lower:
                        # Use ChatSession API for newer models (better for conversations)
                        try:
                            chat = model.start_chat(history=[])
                            
                            # Build first message
                            user_message = messages[0]['content'] if messages and messages[0].get('role') == 'user' else (messages[0]['content'] if messages else "")
                            
                            # Add system prompt to first message if provided
                            if system_prompt and user_message:
                                full_message = f"{system_prompt}\n\n{user_message}"
                            elif system_prompt:
                                full_message = system_prompt
                            else:
                                full_message = user_message or "Hello"
                            
                            # Send message
                            response = chat.send_message(full_message)
                            
                        except Exception as chat_error:
                            # If ChatSession fails, try simple generate_content
                            logger.debug(f"ChatSession failed for {model_name}, trying generate_content: {chat_error}")
                            prompt = system_prompt + "\n\n" if system_prompt else ""
                            prompt += messages[0]['content'] if messages and messages[0].get('role') == 'user' else (messages[0]['content'] if messages else "Hello")
                            response = model.generate_content(prompt)
                    else:
                        # Fallback: build prompt with system instruction for older models
                        prompt_parts = []
                        if system_prompt:
                            prompt_parts.append(system_prompt)
                        
                        # Add conversation history
                        for msg in messages:
                            role = msg.get("role", "user")
                            content = msg.get("content", "")
                            
                            if role == "system":
                                prompt_parts.append(content)
                            elif role == "user":
                                prompt_parts.append(f"User: {content}")
                            elif role == "assistant":
                                prompt_parts.append(f"Assistant: {content}")
                        
                        # Generate response
                        response = model.generate_content("\n".join(prompt_parts) or "Hello")
                    
                    # If we get here, the model worked!
                    logger.info(f"Successfully used Gemini model: {model_name}")
                    break  # Exit the retry loop
                    
                except Exception as e:
                    logger.debug(f"Model {model_name} failed: {e}")
                    last_error = e
                    
                    # If this was the last model to try, raise the error
                    if attempt == len(model_names) - 1:
                        error_msg = f"Could not use any Gemini model. "
                        error_msg += f"Tried: {', '.join(model_names)}. "
                        error_msg += f"Last error: {str(last_error)}. "
                        error_msg += "Please verify your API key has access to Gemini models."
                        raise ValueError(error_msg) from e
                    continue  # Try next model
            
            # Handle response text extraction
            if response is None:
                raise ValueError("No response received from any Gemini model")
            
            if hasattr(response, 'text'):
                return response.text
            elif hasattr(response, 'candidates') and response.candidates:
                # Handle candidate-based response
                if response.candidates[0].content and response.candidates[0].content.parts:
                    return response.candidates[0].content.parts[0].text
            else:
                return str(response)
            
        except Exception as e:
            logger.error(f"Error generating Gemini chat response: {e}", exc_info=True)
            raise

