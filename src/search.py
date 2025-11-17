"""
Semantic search interface combining embedder, indexer, and ranking.
"""

from typing import List, Dict, Optional
from .embedder import Embedder
from .indexer import FAISSIndexer


class SemanticSearch:
    """Main semantic search engine."""
    
    def __init__(self, embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize semantic search.
        
        Args:
            embedding_model: Model name for embeddings
        """
        self.embedder = Embedder(embedding_model)
        self.indexer = FAISSIndexer(self.embedder.embedding_dim)
    
    def index_chunks(self, chunks: List[Dict[str, str]]) -> None:
        """
        Index document chunks.
        
        Args:
            chunks: List of chunk dictionaries with 'text' key
        """
        texts = [chunk["text"] for chunk in chunks]
        embeddings = self.embedder.embed_texts(texts)
        self.indexer.add_embeddings(embeddings, chunks)
    
    def search(self, query: str, k: int = 5) -> List[Dict]:
        """
        Search for relevant chunks.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of result dictionaries with text and metadata
        """
        query_embedding = self.embedder.embed_single(query)
        distances, metadata_list = self.indexer.search(query_embedding, k)
        
        results = []
        for distance, metadata in zip(distances, metadata_list):
            result = metadata.copy()
            result["similarity_score"] = 1 / (1 + distance)  # Convert distance to similarity
            results.append(result)
        
        return results
    
    def save_index(self, index_path: str, metadata_path: str) -> None:
        """Save index to disk."""
        self.indexer.save(index_path, metadata_path)
    
    def load_index(self, index_path: str, metadata_path: str) -> None:
        """Load index from disk."""
        self.indexer.load(index_path, metadata_path)
