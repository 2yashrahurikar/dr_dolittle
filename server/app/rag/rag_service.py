"""
RAG service: Orchestrates document processing, embedding, and retrieval
"""
import logging
from typing import List, Dict, Any, Optional
from app.rag.document_processor import DocumentProcessor
from app.rag.embedding_service import EmbeddingService
from app.rag.vector_store import VectorStore

logger = logging.getLogger(__name__)


class RAGService:
    """Retrieval-Augmented Generation service"""
    
    def __init__(self):
        """Initialize RAG service"""
        self.document_processor = DocumentProcessor(
            chunk_size=1000,
            chunk_overlap=200
        )
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()
    
    async def process_and_store_document(
        self,
        file_content: bytes,
        filename: str,
        file_type: str,
        user_id: Optional[str] = None
    ) -> List[str]:
        """
        Process document and store in vector database
        
        Args:
            file_content: File content as bytes
            filename: Original filename
            file_type: Type of file (pdf, markdown, text)
            user_id: Optional user ID
            
        Returns:
            List of stored point IDs
        """
        try:
            logger.info(f"Processing document: {filename} (type: {file_type})")
            
            # Process document into chunks
            if file_type == 'pdf':
                chunks = self.document_processor.process_pdf(file_content, filename)
            elif file_type == 'markdown':
                content = file_content.decode('utf-8')
                chunks = self.document_processor.process_markdown(content, filename)
            elif file_type == 'text':
                content = file_content.decode('utf-8')
                chunks = self.document_processor.process_text(content, filename)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
            
            # Generate embeddings
            chunks_with_embeddings = await self.embedding_service.embed_chunks(chunks)
            
            # Store in vector database
            point_ids = await self.vector_store.add_documents(
                chunks_with_embeddings,
                user_id=user_id
            )
            
            logger.info(f"Stored {len(point_ids)} chunks from {filename}")
            return point_ids
            
        except Exception as e:
            logger.error(f"Error processing document {filename}: {e}", exc_info=True)
            raise
    
    async def retrieve_relevant_context(
        self,
        query: str,
        user_id: Optional[str] = None,
        limit: int = 5,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant context for a query
        
        Args:
            query: User query
            user_id: Optional user ID for filtering
            limit: Maximum number of results
            filters: Additional metadata filters
            
        Returns:
            List of relevant document chunks with metadata
        """
        try:
            # Generate query embedding
            query_embedding = await self.embedding_service.generate_embedding(query)
            
            # Search vector store
            results = await self.vector_store.search(
                query_embedding=query_embedding,
                limit=limit,
                user_id=user_id,
                filters=filters
            )
            
            logger.debug(f"Retrieved {len(results)} relevant chunks for query")
            return results
            
        except Exception as e:
            logger.error(f"Error retrieving context for query: {e}", exc_info=True)
            raise
    
    async def delete_document(
        self,
        filename: str,
        user_id: Optional[str] = None
    ) -> int:
        """
        Delete a document from vector store
        
        Args:
            filename: Document filename
            user_id: Optional user ID for filtering
            
        Returns:
            Number of deleted points
        """
        try:
            filters = {'source': filename}
            if user_id:
                filters['user_id'] = user_id
            
            deleted_count = await self.vector_store.delete_by_metadata(filters)
            logger.info(f"Deleted {deleted_count} chunks for document {filename}")
            
            return deleted_count
            
        except Exception as e:
            logger.error(f"Error deleting document {filename}: {e}", exc_info=True)
            raise

