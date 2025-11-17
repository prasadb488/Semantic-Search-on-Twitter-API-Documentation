"""
Document chunker for splitting markdown files into manageable chunks.
"""

from typing import List, Dict, Tuple
import re


class DocumentChunker:
    """Splits documents into overlapping chunks."""
    
    def __init__(self, chunk_size: int = 500, overlap: int = 100):
        """
        Initialize chunker.
        
        Args:
            chunk_size: Target size for each chunk (in characters)
            overlap: Number of overlapping characters between chunks
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_text(self, text: str, source: str = "") -> List[Dict[str, str]]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            source: Source identifier (e.g., filename)
            
        Returns:
            List of chunk dictionaries with text and metadata
        """
        chunks = []
        
        # Split by paragraphs first (separated by double newlines)
        paragraphs = text.split("\n\n")
        
        current_chunk = ""
        chunk_num = 0
        
        for paragraph in paragraphs:
            # If adding this paragraph exceeds chunk_size, save current chunk
            if len(current_chunk) + len(paragraph) > self.chunk_size and current_chunk:
                chunks.append({
                    "text": current_chunk.strip(),
                    "source": source,
                    "chunk_id": chunk_num,
                    "char_count": len(current_chunk)
                })
                
                # Add overlap - include last sentences
                current_chunk = self._get_overlap(current_chunk)
                chunk_num += 1
            
            current_chunk += paragraph + "\n\n"
        
        # Add final chunk
        if current_chunk.strip():
            chunks.append({
                "text": current_chunk.strip(),
                "source": source,
                "chunk_id": chunk_num,
                "char_count": len(current_chunk)
            })
        
        return chunks
    
    def _get_overlap(self, text: str) -> str:
        """Get last overlap characters from text."""
        if len(text) <= self.overlap:
            return text
        return text[-self.overlap:]
    
    def chunk_documents(self, documents: Dict[str, str]) -> List[Dict[str, str]]:
        """
        Chunk multiple documents.
        
        Args:
            documents: Dictionary of filename -> content
            
        Returns:
            List of all chunks from all documents
        """
        all_chunks = []
        
        for filename, content in documents.items():
            chunks = self.chunk_text(content, source=filename)
            all_chunks.extend(chunks)
        
        return all_chunks
