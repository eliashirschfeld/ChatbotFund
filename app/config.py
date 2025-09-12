from pydantic import BaseModel
import os

class Settings(BaseModel):
    vector_backend: str = os.getenv("VECTOR_BACKEND", "faiss")
    data_dir: str = os.getenv("DATA_DIR", "/app/data")
    upload_dir: str = os.getenv("UPLOAD_DIR", "/app/data/uploads")
    index_dir: str = os.getenv("INDEX_DIR", "/app/data/index")

    llm_provider: str = os.getenv("LLM_PROVIDER", "google")
    llm_model: str = os.getenv("LLM_MODEL", "gemini-2.5-flash")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "text-embedding-001")
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")

    weaviate_endpoint: str = os.getenv("WEAVIATE_ENDPOINT", "http://weaviate:8080")

    mcp_pdf_server_url: str = os.getenv("MCP_PDF_SERVER_URL", "http://mcp-pdf:8081")

    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))

settings = Settings()
