"""
Vector store operations with Qdrant
"""
import logging
from typing import List, Dict, Any, Optional
from uuid import uuid4
from qdrant_client.models import PointStruct, Filter, FieldCondition, MatchValue
from app.qdrant.client import get_qdrant_client
from app.core.config import settings

logger = logging.getLogger(__name__)


class VectorStore:
    """Vector store operations for Qdrant"""
    
    def __init__(self, collection_name: str = None):
        """
        Initialize vector store
        
        Args:
            collection_name: Qdrant collection name (defaults to config value)
        """
        self.collection_name = collection_name or settings.QDRANT_COLLECTION_NAME
        self.client = get_qdrant_client()
    
    async def add_documents(
        self,
        chunks: List[Dict[str, Any]],
        user_id: Optional[str] = None
    ) -> List[str]:
        """
        Add document chunks to vector store
        
        Args:
            chunks: List of chunks with 'embedding', 'text', and 'metadata'
            user_id: Optional user ID for filtering
            
        Returns:
            List of point IDs
        """
        try:
            points = []
            
            for chunk in chunks:
                point_id = str(uuid4())
                
                # Prepare metadata
                payload = {
                    'text': chunk['text'],
                    **chunk.get('metadata', {})
                }
                
                if user_id:
                    payload['user_id'] = user_id
                
                point = PointStruct(
                    id=point_id,
                    vector=chunk['embedding'],
                    payload=payload
                )
                points.append(point)
            
            # Upsert points
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            
            point_ids = [str(p.id) for p in points]
            logger.info(f"Added {len(point_ids)} points to vector store")
            
            return point_ids
            
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {e}", exc_info=True)
            raise
    
    async def search(
        self,
        query_embedding: List[float],
        limit: int = 5,
        score_threshold: float = 0.7,
        user_id: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar documents
        
        Args:
            query_embedding: Query embedding vector
            limit: Maximum number of results
            score_threshold: Minimum similarity score
            user_id: Optional user ID filter
            filters: Additional metadata filters
            
        Returns:
            List of search results with text, metadata, and score
        """
        try:
            # Build filter
            qdrant_filter = None
            conditions = []
            
            if user_id:
                conditions.append(
                    FieldCondition(
                        key='user_id',
                        match=MatchValue(value=user_id)
                    )
                )
            
            if filters:
                for key, value in filters.items():
                    conditions.append(
                        FieldCondition(
                            key=key,
                            match=MatchValue(value=value)
                        )
                    )
            
            if conditions:
                from qdrant_client.models import Filter as QdrantFilter
                qdrant_filter = QdrantFilter(must=conditions)
            
            # Search
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit,
                score_threshold=score_threshold,
                query_filter=qdrant_filter
            )
            
            # Format results
            formatted_results = []
            for result in results:
                formatted_results.append({
                    'text': result.payload.get('text', ''),
                    'metadata': {
                        k: v for k, v in result.payload.items()
                        if k != 'text'
                    },
                    'score': result.score
                })
            
            logger.debug(f"Found {len(formatted_results)} similar documents")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching vector store: {e}", exc_info=True)
            raise
    
    async def delete_by_metadata(
        self,
        filters: Dict[str, Any]
    ) -> int:
        """
        Delete documents by metadata filters
        
        Args:
            filters: Metadata filters (e.g., {'source': 'filename.pdf'})
            
        Returns:
            Number of deleted points
        """
        try:
            # Build filter
            conditions = []
            for key, value in filters.items():
                conditions.append(
                    FieldCondition(
                        key=key,
                        match=MatchValue(value=value)
                    )
                )
            
            from qdrant_client.models import Filter as QdrantFilter
            qdrant_filter = QdrantFilter(must=conditions)
            
            # Delete by filter
            # Note: Qdrant doesn't have direct delete by filter in all versions
            # We'll need to search first, then delete by IDs
            results = self.client.scroll(
                collection_name=self.collection_name,
                scroll_filter=qdrant_filter,
                limit=10000  # Adjust based on expected volume
            )
            
            if results[0]:  # results is a tuple (points, next_page_offset)
                point_ids = [str(point.id) for point in results[0]]
                if point_ids:
                    self.client.delete(
                        collection_name=self.collection_name,
                        points_selector=point_ids
                    )
                    logger.info(f"Deleted {len(point_ids)} points")
                    return len(point_ids)
            
            return 0
            
        except Exception as e:
            logger.error(f"Error deleting from vector store: {e}", exc_info=True)
            raise

