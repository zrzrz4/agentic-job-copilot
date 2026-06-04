import math
import re
from collections import Counter


TOKEN_PATTERN = re.compile(r"[A-Za-z0-9_+#.-]+|[\u4e00-\u9fff]{2,}")


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_PATTERN.findall(text or "")]


class TfidfRetriever:
    def __init__(self, documents: list[dict]):
        self.documents = documents
        self.doc_tokens = [tokenize(doc["title"] + " " + doc["text"]) for doc in documents]
        self.doc_freq = Counter()
        for tokens in self.doc_tokens:
            self.doc_freq.update(set(tokens))
        self.doc_count = max(len(documents), 1)

    def _idf(self, token: str) -> float:
        return math.log((self.doc_count + 1) / (self.doc_freq.get(token, 0) + 1)) + 1

    def _vector(self, tokens: list[str]) -> dict[str, float]:
        counts = Counter(tokens)
        total = max(sum(counts.values()), 1)
        return {token: (count / total) * self._idf(token) for token, count in counts.items()}

    @staticmethod
    def _cosine(left: dict[str, float], right: dict[str, float]) -> float:
        shared = set(left) & set(right)
        dot = sum(left[token] * right[token] for token in shared)
        left_norm = math.sqrt(sum(value * value for value in left.values()))
        right_norm = math.sqrt(sum(value * value for value in right.values()))
        if not left_norm or not right_norm:
            return 0.0
        return dot / (left_norm * right_norm)

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        query_vector = self._vector(tokenize(query))
        scored = []
        for doc, tokens in zip(self.documents, self.doc_tokens):
            score = self._cosine(query_vector, self._vector(tokens))
            scored.append({"id": doc["id"], "title": doc["title"], "text": doc["text"], "score": round(score, 4)})
        return sorted(scored, key=lambda item: item["score"], reverse=True)[:top_k]
