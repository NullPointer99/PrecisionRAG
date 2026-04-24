from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from fastembed import TextEmbedding
from app.core.config import settings
from typing import List, Dict, Any
import uuid

class VectorStore:
    def __init__(self):
        # Local disk mode
        self.client = QdrantClient(path=settings.QDRANT_PATH)
        self.embedding_model = TextEmbedding(model_name=settings.EMBEDDING_MODEL)
        
        self._ensure_collection(settings.QDRANT_COLLECTION)
        self._ensure_collection(settings.QDRANT_CACHE_COLLECTION)

    def _ensure_collection(self, collection_name: str):
        if not self.client.collection_exists(collection_name=collection_name):
            dummy_embed = next(self.embedding_model.embed(["dummy"]))
            vec_size = len(dummy_embed)
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(size=vec_size, distance=Distance.COSINE)
            )

    def index_chunks(self, chunks: List[Dict[str, Any]]):
        if not chunks:
            return
            
        texts = [chunk["text"] for chunk in chunks]
        embeddings = list(self.embedding_model.embed(texts))
        
        points = []
        for i, chunk in enumerate(chunks):
            points.append(
                PointStruct(
                    id=str(uuid.uuid5(uuid.NAMESPACE_DNS, chunk["id"])),
                    vector=embeddings[i].tolist(),
                    payload={
                        "document_id": chunk["document_id"],
                        "text": chunk["text"],
                        "page_number": chunk["page_number"],
                        "original_id": chunk["id"]
                    }
                )
            )
            
        self.client.upsert(
            collection_name=settings.QDRANT_COLLECTION,
            points=points
        )

    def search(self, query: str, top_k: int = 20) -> List[Dict[str, Any]]:
        query_vector = next(self.embedding_model.embed([query])).tolist()
        
        results = self.client.search(
            collection_name=settings.QDRANT_COLLECTION,
            query_vector=query_vector,
            limit=top_k
        )
        
        return [
            {
                "id": hit.payload["original_id"],
                "text": hit.payload["text"],
                "page_number": hit.payload["page_number"],
                "score": hit.score
            }
            for hit in results
        ]
        
    def check_cache(self, query: str, threshold: float = 0.95) -> Dict[str, Any]:
        """Semantic cache check"""
        query_vector = next(self.embedding_model.embed([query])).tolist()
        
        results = self.client.search(
            collection_name=settings.QDRANT_CACHE_COLLECTION,
            query_vector=query_vector,
            limit=1
        )
        
        if results and results[0].score >= threshold:
            return results[0].payload
        return None
        
    def cache_response(self, query: str, response: Dict[str, Any]):
        query_vector = next(self.embedding_model.embed([query])).tolist()
        point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, query))
        
        self.client.upsert(
            collection_name=settings.QDRANT_CACHE_COLLECTION,
            points=[
                PointStruct(
                    id=point_id,
                    vector=query_vector,
                    payload={"query": query, "response": response}
                )
            ]
        )

vector_store = VectorStore()
