"""
Document processing and chunking
"""
import logging
from typing import List, Dict, Any
from io import BytesIO
import pypdf
from bs4 import BeautifulSoup
import markdown

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Process documents and create chunks"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize document processor
        
        Args:
            chunk_size: Size of each chunk in characters
            chunk_overlap: Overlap between chunks in characters
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def process_pdf(self, file_content: bytes, filename: str) -> List[Dict[str, Any]]:
        """
        Process PDF file
        
        Args:
            file_content: PDF file bytes
            filename: Original filename
            
        Returns:
            List of document chunks with metadata
        """
        try:
            pdf_file = BytesIO(file_content)
            pdf_reader = pypdf.PdfReader(pdf_file)
            
            text_content = []
            for page_num, page in enumerate(pdf_reader.pages, start=1):
                text = page.extract_text()
                if text.strip():
                    text_content.append({
                        'text': text,
                        'page': page_num,
                        'source': filename
                    })
            
            # Combine all pages and chunk
            full_text = '\n\n'.join([chunk['text'] for chunk in text_content])
            chunks = self._chunk_text(full_text, filename, 'pdf')
            
            # Add page numbers to chunks if possible
            for i, chunk in enumerate(chunks):
                # Approximate page number based on position
                total_pages = len(text_content)
                if total_pages > 0:
                    chunk['metadata']['approximate_page'] = int(
                        (i / len(chunks)) * total_pages
                    ) + 1
            
            logger.info(f"Processed PDF {filename}: {len(chunks)} chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"Error processing PDF {filename}: {e}", exc_info=True)
            raise
    
    def process_markdown(self, content: str, filename: str) -> List[Dict[str, Any]]:
        """
        Process Markdown content
        
        Args:
            content: Markdown content as string
            filename: Original filename
            
        Returns:
            List of document chunks with metadata
        """
        try:
            # Convert markdown to text (can also keep HTML for richer context)
            html = markdown.markdown(content)
            soup = BeautifulSoup(html, 'html.parser')
            text = soup.get_text()
            
            chunks = self._chunk_text(text, filename, 'markdown')
            logger.info(f"Processed Markdown {filename}: {len(chunks)} chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"Error processing Markdown {filename}: {e}", exc_info=True)
            raise
    
    def process_text(self, content: str, filename: str) -> List[Dict[str, Any]]:
        """
        Process plain text content
        
        Args:
            content: Text content as string
            filename: Original filename
            
        Returns:
            List of document chunks with metadata
        """
        try:
            chunks = self._chunk_text(content, filename, 'text')
            logger.info(f"Processed text {filename}: {len(chunks)} chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"Error processing text {filename}: {e}", exc_info=True)
            raise
    
    def _chunk_text(
        self,
        text: str,
        source: str,
        file_type: str
    ) -> List[Dict[str, Any]]:
        """
        Split text into chunks
        
        Args:
            text: Full text content
            source: Source filename
            file_type: Type of file (pdf, markdown, text)
            
        Returns:
            List of chunks with metadata
        """
        chunks = []
        
        # Simple chunking by character count with overlap
        start = 0
        chunk_index = 0
        
        while start < len(text):
            end = start + self.chunk_size
            
            # Try to break at sentence boundaries if near end
            if end < len(text):
                # Look for sentence endings near chunk boundary
                for punct in ['. ', '.\n', '!\n', '?\n']:
                    last_punct = text.rfind(punct, start, end)
                    if last_punct > start + self.chunk_size * 0.7:
                        end = last_punct + 1
                        break
            
            chunk_text = text[start:end].strip()
            
            if chunk_text:
                chunks.append({
                    'text': chunk_text,
                    'metadata': {
                        'source': source,
                        'file_type': file_type,
                        'chunk_index': chunk_index,
                        'start_char': start,
                        'end_char': end,
                    }
                })
                chunk_index += 1
            
            # Move start position with overlap
            start = end - self.chunk_overlap
            if start <= 0:
                start = end
        
        return chunks

