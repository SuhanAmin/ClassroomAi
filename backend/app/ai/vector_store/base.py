from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import numpy as np


class VectorStoreBase(ABC):
    """Abstract vector store interface. Swap FAISS for Qdrant/Pinecone later."""

    @abstractmethod
    def add_documents(
        self, class_id: str, chunks: List[str], embeddings: np.ndarray, metadata: List[Dict]
    ) -> List[int]:
        """Add documents to the vector store. Returns list of assigned IDs."""
        ...

    @abstractmethod
    def search(
        self, class_id: str, query_embedding: np.ndarray, top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """Search for similar documents. Returns list of {text, metadata, score}."""
        ...

    @abstractmethod
    def delete_by_source(self, class_id: str, source_id: str) -> int:
        """Delete all chunks for a specific source. Returns count deleted."""
        ...

    @abstractmethod
    def get_index_stats(self, class_id: str) -> Dict[str, Any]:
        """Get stats about the index for a class."""
        ...
