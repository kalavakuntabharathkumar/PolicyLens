import re
from collections import Counter
from math import log

STOP = {"the","a","an","and","or","to","of","is","are","in","on","for","how","i","do","can","my"}

def tokens(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]

class HybridRetriever:
    """Small, dependency-light BM25 + optional sentence-transformer retrieval."""
    def __init__(self, documents, dense_weight=0.35):
        self.documents = documents
        self.dense_weight = dense_weight
        self.term_counts = [Counter(tokens(d["section"] + " " + d["text"])) for d in documents]
        self.lengths = [sum(c.values()) for c in self.term_counts]
        self.avg_length = sum(self.lengths) / max(1, len(self.lengths))
        self._embedder = None
        self._vectors = None
        self._chroma_collection = None
        try:
            import chromadb
            client = chromadb.Client()
            self._chroma_collection = client.get_or_create_collection("policylens_sections")
        except Exception:
            self._chroma_collection = None
        try:
            from sentence_transformers import SentenceTransformer
            import numpy as np
            self._embedder = SentenceTransformer("all-MiniLM-L6-v2")
            corpus = [d["section"] + " " + d["text"] for d in documents]
            self._vectors = self._embedder.encode(corpus, normalize_embeddings=True)
            if self._chroma_collection is not None and documents:
                ids = [f"section-{i}" for i in range(len(documents))]
                self._chroma_collection.upsert(
                    ids=ids,
                    documents=corpus,
                    embeddings=self._vectors.tolist(),
                    metadatas=[{"source":d["source"],"section":d["section"]} for d in documents]
                )
        except Exception:
            pass

    def search(self, query, limit=3):
        terms = tokens(query)
        n = len(self.documents)
        scores = []
        for i, counts in enumerate(self.term_counts):
            score = 0.0
            for term in terms:
                df = sum(1 for c in self.term_counts if c[term])
                idf = log(1 + (n - df + 0.5) / (df + 0.5))
                freq = counts[term]
                denom = freq + 1.5 * (1 - 0.75 + 0.75 * self.lengths[i] / max(1, self.avg_length))
                score += idf * (freq * 2.5 / max(0.01, denom))
            scores.append(score)
        if self._embedder is not None and self._vectors is not None:
            import numpy as np
            vector = self._embedder.encode([query], normalize_embeddings=True)[0]
            dense = np.dot(self._vectors, vector)
            lo, hi = min(scores, default=0), max(scores, default=1)
            span = max(hi - lo, 1e-9)
            scores = [(1-self.dense_weight)*((s-lo)/span) + self.dense_weight*max(0,float(d))
                      for s,d in zip(scores,dense)]
        ranked = sorted(enumerate(scores), key=lambda item: item[1], reverse=True)
        return [(self.documents[i], score) for i, score in ranked[:limit] if score > 0]
