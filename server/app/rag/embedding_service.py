"""
Embedding service using OpenAI or Gemini
"""
import logging
from typing import List, Dict, Any
from openai import OpenAI
from app.core.config import settings
from app.rag.gemini_service import GeminiService

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for generating embeddings"""
    
    def __init__(self):
        """Initialize embedding service"""
        self.provider = settings.LLM_PROVIDER.lower()
        
        if self.provider == "gemini":
            self.gemini_service = GeminiService()
            self.openai_client = None
        elif self.provider == "openai":
            if not settings.OPENAI_API_KEY:
                logger.warning("OpenAI API key not set. Embeddings will not work.")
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
    
    async def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        if self.provider == "gemini":
            if not self.gemini_service or not self.gemini_service.client:
                raise ValueError("Gemini API key not configured")
            return await self.gemini_service.generate_embedding(text)
        else:
            if not self.openai_client:
                raise ValueError("OpenAI API key not configured")
            
            try:
                response = self.openai_client.embeddings.create(
                    model=settings.OPENAI_EMBEDDING_MODEL,
                    input=text
                )
                
                return response.data[0].embedding
                
            except Exception as e:
                logger.error(f"Error generating embedding: {e}", exc_info=True)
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
        if self.provider == "gemini":
            if not self.gemini_service or not self.gemini_service.client:
                raise ValueError("Gemini API key not configured")
            return await self.gemini_service.generate_embeddings_batch(texts, batch_size)
        else:
            if not self.openai_client:
                raise ValueError("OpenAI API key not configured")
            
            all_embeddings = []
            
            try:
                # Process in batches
                for i in range(0, len(texts), batch_size):
                    batch = texts[i:i + batch_size]
                    
                    response = self.openai_client.embeddings.create(
                        model=settings.OPENAI_EMBEDDING_MODEL,
                        input=batch
                    )
                    
                    batch_embeddings = [item.embedding for item in response.data]
                    all_embeddings.extend(batch_embeddings)
                    
                    logger.debug(f"Generated embeddings for batch {i//batch_size + 1}")
                
                logger.info(f"Generated {len(all_embeddings)} embeddings")
                return all_embeddings
                
            except Exception as e:
                logger.error(f"Error generating batch embeddings: {e}", exc_info=True)
                raise
    
    async def embed_chunks(
        self,
        chunks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Add embeddings to document chunks
        
        Args:
            chunks: List of document chunks (with 'text' and 'metadata')
            
        Returns:
            List of chunks with added 'embedding' field
        """
        texts = [chunk['text'] for chunk in chunks]
        embeddings = await self.generate_embeddings_batch(texts)
        
        # Add embeddings to chunks
        for i, chunk in enumerate(chunks):
            chunk['embedding'] = embeddings[i]
        
        return chunks

