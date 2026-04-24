from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "Document QA Backend"
    VERSION: str = "1.0.0"
    
    # Qdrant Settings
    QDRANT_PATH: str = "./qdrant_data"
    QDRANT_COLLECTION: str = "documents"
    QDRANT_CACHE_COLLECTION: str = "query_cache"
    
    # FastEmbed Settings
    EMBEDDING_MODEL: str = "BAAI/bge-small-en-v1.5" # Very fast, lightweight, high accuracy
    
    # Reranker Settings
    RERANKER_MODEL: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    
    # LLM Settings
    GEMINI_API_KEY: Optional[str] = None
    
    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()
