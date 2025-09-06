from pydantic import BaseModel
import os
from dotenv import load_dotenv

vector_store = "weaviate"  # or "pinecone"

load_dotenv()

class Settings(BaseModel):
    GOOGLE_API_KEY: str | None = os.getenv("GOOGLE_API_KEY")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gemini-2.5-flash-lite")
    EMBED_MODEL: str = os.getenv("EMBED_MODEL", "gemini-embedding-004")

    VECTOR_STORE: str = os.getenv("VECTOR_STORE", vector_store)  # or "pinecone"

    # Pinecone
    PINECONE_API_KEY: str | None = os.getenv("PINECONE_API_KEY")
    PINECONE_ENV: str = os.getenv("PINECONE_ENV", "us-east-1")
    PINECONE_INDEX: str = os.getenv("PINECONE_INDEX", "agentic-app-index")

    # Weaviate
    WEAVIATE_HTTP: str = os.getenv("WEAVIATE_HTTP", "http://localhost:8080")
    WEAVIATE_GRPC: str = os.getenv("WEAVIATE_GRPC", "http://localhost:50051")
    WEAVIATE_CLASS: str = os.getenv("WEAVIATE_CLASS", "AgenticChunk")

    DEFAULT_NAMESPACE: str = os.getenv("DEFAULT_NAMESPACE", "public")
    MAX_CHUNK_TOKENS: int = int(os.getenv("MAX_CHUNK_TOKENS", 800))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", 120))

settings = Settings()