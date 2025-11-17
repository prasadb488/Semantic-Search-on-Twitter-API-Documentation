"""
FAISS vector index for similarity search.
"""

from typing import List, Dict, Tuple, Optional
import numpy as np
from pathlib import Path
import json


class FAISSIndexer:
    """Builds and manages FAISS vector index."""
    
    def __init__(self, embedding_dim: int = 384):
        """
        Initialize FAISS indexer.
        
        Args:
            embedding_dim: Dimension of embeddings
        """
        self.embedding_dim = embedding_dim
        self.index = None
        self.metadata = []
        self._initialize_index()
    
    def _initialize_index(self) -> None:
        """Initialize FAISS index."""
        try:
            import faiss
            # Create L2 (Euclidean) index
            self.index = faiss.IndexFlatL2(self.embedding_dim)
            print(f"FAISS index initialized (dim={self.embedding_dim})")
        except ImportError:
            raise ImportError("faiss not installed. Run: pip install faiss-cpu")
    
    def add_embeddings(self, embeddings: np.ndarray, metadata: List[Dict]) -> None:
        """
        Add embeddings to index.
        
        Args:
            embeddings: Numpy array of embeddings (num_items, embedding_dim)
            metadata: List of metadata dictionaries for each embedding
        """
        if embeddings.shape[1] != self.embedding_dim:
            raise ValueError(
                f"Embedding dimension {embeddings.shape[1]} != index dimension {self.embedding_dim}"
            )
        
        # Convert to float32 if needed
        embeddings = embeddings.astype(np.float32)
        
        self.index.add(embeddings)
        self.metadata.extend(metadata)
        print(f"Added {len(embeddings)} embeddings to index. Total: {self.index.ntotal}")
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> Tuple[List[float], List[Dict]]:
        """
        Search for similar embeddings.
        
        Args:
            query_embedding: Query embedding vector
            k: Number of results to return
            
        Returns:
            Tuple of (distances, metadata_list)
        """
        query_embedding = query_embedding.astype(np.float32).reshape(1, -1)
        distances, indices = self.index.search(query_embedding, k)
        
        results = []
        for idx in indices[0]:
            if idx < len(self.metadata):
                results.append(self.metadata[idx])
        
        return distances[0].tolist(), results
    
    def save(self, index_path: str, metadata_path: str) -> None:
        """
        Save index and metadata to disk.
        
        Args:
            index_path: Path to save FAISS index
            metadata_path: Path to save metadata JSON
        """
        import faiss
        
        Path(index_path).parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, index_path)
        
        with open(metadata_path, "w") as f:
            json.dump(self.metadata, f, indent=2)
        
        print(f"Index saved to {index_path}")
        print(f"Metadata saved to {metadata_path}")
    
    def load(self, index_path: str, metadata_path: str) -> None:
        """
        Load index and metadata from disk.
        
        Args:
            index_path: Path to FAISS index
            metadata_path: Path to metadata JSON
        """
        import faiss
        
        if not Path(index_path).exists():
            raise FileNotFoundError(f"Index file not found: {index_path}")
        if not Path(metadata_path).exists():
            raise FileNotFoundError(f"Metadata file not found: {metadata_path}")
        
        self.index = faiss.read_index(index_path)
        
        with open(metadata_path, "r") as f:
            self.metadata = json.load(f)
        
        print(f"Index loaded from {index_path}")
        print(f"Metadata loaded. Total items: {len(self.metadata)}")
