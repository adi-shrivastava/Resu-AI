from pathlib import Path

import numpy as np


class VectorStore:
    def __init__(self):
        self.vectors: dict[int, np.ndarray] = {}
        try:
            import faiss
            self.faiss = faiss
        except Exception:
            self.faiss = None

    def add(self, candidate_id: int, embedding: list[float]):
        vector = np.asarray(embedding, dtype=np.float32)
        norm = np.linalg.norm(vector)
        if norm:
            vector = vector / norm
        self.vectors[candidate_id] = vector

    def top(self, job_embedding: list[float], limit: int = 100) -> list[int]:
        if not self.vectors:
            return []
        query = np.asarray(job_embedding, dtype=np.float32)
        norm = np.linalg.norm(query)
        if norm:
            query = query / norm

        ids = list(self.vectors)
        matrix = np.vstack([self.vectors[candidate_id] for candidate_id in ids])
        similarities = matrix @ query
        order = np.argsort(-similarities)[:limit]
        return [ids[index] for index in order]
