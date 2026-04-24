from sentence_transformers import CrossEncoder
from app.core.config import settings
from typing import List, Dict, Any

class Reranker:
    def __init__(self):
        self.model = CrossEncoder(settings.RERANKER_MODEL, max_length=512)

    def rerank(self, query: str, documents: List[Dict[str, Any]], top_k: int = 5) -> List[Dict[str, Any]]:
        if not documents:
            return []
            
        pairs = [[query, doc["text"]] for doc in documents]
        scores = self.model.predict(pairs)
        
        # Attach scores to documents and sort
        for i, doc in enumerate(documents):
            # Convert float32 to standard float for serialization
            doc["score"] = float(scores[i])
            
        documents.sort(key=lambda x: x["score"], reverse=True)
        return documents[:top_k]

reranker = Reranker()
