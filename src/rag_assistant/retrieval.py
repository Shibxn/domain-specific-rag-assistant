import faiss
import numpy as np


class FaissRetriever:
    """In-memory exact-nearest-neighbour retrieval over normalized vectors."""

    def __init__(self, chunks: list[dict], embeddings: np.ndarray):
        if not chunks:
            raise ValueError("At least one chunk is required")
        vectors = np.asarray(embeddings, dtype="float32")
        if vectors.ndim != 2 or vectors.shape[0] != len(chunks):
            raise ValueError("Embeddings must have one row per chunk")
        faiss.normalize_L2(vectors)
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)
        self.chunks = chunks

    def search(self, query: str, top_k: int = 4) -> list[dict]:
        if not query.strip():
            return []
        if top_k < 1:
            raise ValueError("top_k must be at least 1")

        # Import lazily so the indexing class can be tested without loading the model.
        from .embeddings import embed_texts

        query_vector = embed_texts([query])
        scores, indices = self.index.search(
            query_vector, min(top_k, len(self.chunks))
        )
        results = []
        for score, index in zip(scores[0], indices[0]):
            if index >= 0:
                results.append(
                    {**self.chunks[int(index)], "score": float(score)}
                )
        return results
