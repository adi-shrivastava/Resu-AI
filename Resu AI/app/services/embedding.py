import hashlib
from pathlib import Path

import numpy as np


class EmbeddingService:
    def __init__(self, model_name: str):
        self.model_name = model_name
        self.model = None
        self.cache_dir = Path("data/embeddings")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(model_name)
        except Exception:
            self.model = None

    def embed(self, text: str) -> list[float]:
        digest = hashlib.sha256(
            f"{self.model_name}:{text}".encode("utf-8")
        ).hexdigest()
        cache_file = self.cache_dir / f"{digest}.npy"
        if cache_file.exists():
            return np.load(cache_file).astype(np.float32).tolist()

        if self.model is not None:
            vector = np.asarray(
                self.model.encode(text, normalize_embeddings=True),
                dtype=np.float32,
            )
        else:
            vector = self._hash_embedding(text)

        np.save(cache_file, vector)
        return vector.tolist()

    @staticmethod
    def _hash_embedding(text: str, dimensions: int = 384) -> np.ndarray:
        vector = np.zeros(dimensions, dtype=np.float32)
        for token in text.lower().split():
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "little") % dimensions
            vector[index] += 1.0
        norm = np.linalg.norm(vector)
        return vector / norm if norm else vector


def cosine_similarity(left: list[float], right: list[float]) -> float:
    a = np.asarray(left, dtype=np.float32)
    b = np.asarray(right, dtype=np.float32)
    if not np.any(a) or not np.any(b):
        return 0.0
    score = float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
    return round(max(0.0, min(1.0, (score + 1.0) / 2.0)), 6)
