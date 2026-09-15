import os
import json
import faiss
import numpy as np
from typing import List, Dict, Any
from app.ai.vector_store.base import VectorStoreBase
from app.core.config import settings


class FAISSStore(VectorStoreBase):
    """FAISS-based vector store with class-isolated indexes."""

    def __init__(self, base_path: str = None):
        self.base_path = base_path or settings.VECTOR_STORE_PATH
        self.dimension = settings.EMBEDDING_DIMENSION
        os.makedirs(self.base_path, exist_ok=True)
        self._indexes = {}  # Cache loaded indexes
        self._metadata = {}  # Cache loaded metadata

    def _class_dir(self, class_id: str) -> str:
        path = os.path.join(self.base_path, class_id)
        os.makedirs(path, exist_ok=True)
        return path

    def _index_path(self, class_id: str) -> str:
        return os.path.join(self._class_dir(class_id), "index.faiss")

    def _metadata_path(self, class_id: str) -> str:
        return os.path.join(self._class_dir(class_id), "metadata.json")

    def _load_or_create_index(self, class_id: str):
        if class_id in self._indexes:
            return self._indexes[class_id], self._metadata[class_id]

        index_path = self._index_path(class_id)
        meta_path = self._metadata_path(class_id)

        if os.path.exists(index_path):
            index = faiss.read_index(index_path)
            with open(meta_path, "r") as f:
                metadata = json.load(f)
        else:
            index = faiss.IndexFlatIP(self.dimension)  # Inner product (cosine sim with normalized vectors)
            metadata = []

        self._indexes[class_id] = index
        self._metadata[class_id] = metadata
        return index, metadata

    def _save_index(self, class_id: str):
        index = self._indexes[class_id]
        metadata = self._metadata[class_id]
        faiss.write_index(index, self._index_path(class_id))
        with open(self._metadata_path(class_id), "w") as f:
            json.dump(metadata, f)

    def add_documents(
        self, class_id: str, chunks: List[str], embeddings: np.ndarray, metadata: List[Dict]
    ) -> List[int]:
        index, meta_list = self._load_or_create_index(class_id)

        start_id = index.ntotal
        index.add(embeddings)

        ids = []
        for i, (chunk, meta) in enumerate(zip(chunks, metadata)):
            doc_id = start_id + i
            meta_entry = {
                "id": doc_id,
                "text": chunk,
                **meta,
            }
            meta_list.append(meta_entry)
            ids.append(doc_id)

        self._save_index(class_id)
        return ids

    def search(
        self, class_id: str, query_embedding: np.ndarray, top_k: int = 5
    ) -> List[Dict[str, Any]]:
        index, meta_list = self._load_or_create_index(class_id)

        if index.ntotal == 0:
            return []

        top_k = min(top_k, index.ntotal)
        scores, indices = index.search(query_embedding, top_k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(meta_list):
                continue
            entry = meta_list[idx].copy()
            entry["score"] = float(score)
            results.append(entry)

        return results

    def delete_by_source(self, class_id: str, source_id: str) -> int:
        """Rebuild index excluding chunks from the given source."""
        index, meta_list = self._load_or_create_index(class_id)

        if not meta_list:
            return 0

        # Find IDs to remove
        ids_to_remove = [m["id"] for m in meta_list if m.get("source_id") == source_id]
        deleted_count = len(ids_to_remove)

        if deleted_count > 0:
            # Remove from FAISS index
            index.remove_ids(np.array(ids_to_remove, dtype=np.int64))

            # Filter metadata and re-index sequentially to match FAISS shifted indices
            remaining = [m for m in meta_list if m.get("source_id") != source_id]
            for new_idx, m in enumerate(remaining):
                m["id"] = new_idx

            self._metadata[class_id] = remaining
            self._save_index(class_id)

        return deleted_count

    def get_index_stats(self, class_id: str) -> Dict[str, Any]:
        index, meta_list = self._load_or_create_index(class_id)
        return {
            "total_vectors": index.ntotal,
            "total_metadata": len(meta_list),
            "dimension": self.dimension,
        }
