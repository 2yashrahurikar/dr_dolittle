"""
Qdrant client setup and connection
"""
import logging
from typing import Optional
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from app.core.config import settings

logger = logging.getLogger(__name__)


class QdrantManager:
    """Manager for Qdrant client and collections"""
    
    def __init__(self):
        self.client: Optional[QdrantClient] = None
    
    def connect(self):
        """Connect to Qdrant"""
        try:
            self.client = QdrantClient(
                url=settings.QDRANT_URL,
                timeout=30
            )
            # Test connection
            collections = self.client.get_collections()
            logger.info(f"✓ Connected to Qdrant at {settings.QDRANT_URL}")
            logger.debug(f"Existing collections: {[c.name for c in collections.collections]}")
        except Exception as e:
            logger.error(f"✗ Failed to connect to Qdrant: {e}")
            raise
    
    def disconnect(self):
        """Disconnect from Qdrant"""
        if self.client:
            self.client.close()
            logger.info("✓ Disconnected from Qdrant")
    
    def create_collection(
        self,
        collection_name: str,
        vector_size: int = 768,  # Default to Gemini (768), OpenAI is 1536
        distance: Distance = Distance.COSINE
    ) -> bool:
        """
        Create a Qdrant collection
        
        Args:
            collection_name: Name of the collection
            vector_size: Size of vectors (embedding dimension)
            distance: Distance metric (COSINE, EUCLIDEAN, DOT)
            
        Returns:
            True if created successfully
        """
        if not self.client:
            self.connect()
        
        try:
            # Check if collection exists
            collections = self.client.get_collections()
            existing_names = [c.name for c in collections.collections]
            
            if collection_name in existing_names:
                logger.info(f"Collection '{collection_name}' already exists")
                return True
            
            # Create collection
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=distance
                )
            )
            
            logger.info(f"✓ Created Qdrant collection: {collection_name}")
            return True
        except Exception as e:
            logger.error(f"Error creating collection {collection_name}: {e}")
            raise
    
    def get_client(self) -> QdrantClient:
        """Get Qdrant client instance"""
        if not self.client:
            self.connect()
        return self.client


# Global Qdrant manager instance
qdrant_manager = QdrantManager()


def get_qdrant_client() -> QdrantClient:
    """Get Qdrant client"""
    return qdrant_manager.get_client()


async def connect_qdrant():
    """Connect to Qdrant (for startup)"""
    qdrant_manager.connect()
    
    # Create default collections
    try:
        # Medical knowledge collection
        # Determine vector size based on provider
        from app.core.config import settings as config_settings
        if config_settings.LLM_PROVIDER.lower() == "gemini":
            vector_size = 768  # Gemini embedding size
        else:
            vector_size = 1536  # OpenAI embedding size
        
        qdrant_manager.create_collection(
            collection_name=settings.QDRANT_COLLECTION_NAME,
            vector_size=vector_size,
            distance=Distance.COSINE
        )
        logger.info("✓ Qdrant collections initialized")
    except Exception as e:
        logger.error(f"Error initializing Qdrant collections: {e}")
        raise


async def close_qdrant():
    """Close Qdrant connection (for shutdown)"""
    qdrant_manager.disconnect()

