"""
Embedding generation using SentenceTransformer or OpenAI.
"""

from typing import List, Optional
import numpy as np


class Embedder:
    """Generates embeddings for text chunks."""
    
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize embedder.
        
        Args:
            model_name: Model to use for embeddings
                - SentenceTransformer models: "sentence-transformers/all-MiniLM-L6-v2"
                - OpenAI: "text-embedding-3-small" (requires API key)
        """
        self.model_name = model_name
        self.model = None
        self.embedding_dim = None
        self._initialize_model()
    
    def _initialize_model(self) -> None:
        """Initialize the embedding model."""
        try:
            from sentence_transformers import SentenceTransformer
            print(f"Loading model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            # Get embedding dimension from a sample
            sample_embedding = self.model.encode("test")
            self.embedding_dim = len(sample_embedding)
            print(f"Model loaded. Embedding dimension: {self.embedding_dim}")
        except ImportError:
            raise ImportError("sentence-transformers not installed. Run: pip install sentence-transformers")
    
    def embed_texts(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            batch_size: Batch size for processing
            
        Returns:
            Numpy array of embeddings (num_texts, embedding_dim)
        """
        print(f"Embedding {len(texts)} texts...")
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=True,
            convert_to_numpy=True
        )
        return embeddings
    
    def embed_single(self, text: str) -> np.ndarray:
        """
        Embed a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        return self.model.encode([text], convert_to_numpy=True)[0]
