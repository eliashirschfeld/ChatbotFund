from typing import Optional
from langchain_core.language_models import BaseChatModel
from langchain_core.embeddings import Embeddings
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
import os

def get_llm(provider: str, model: str, api_key: Optional[str] = None) -> BaseChatModel:
    if provider == "google":
        key = api_key or os.getenv("GEMINI_API_KEY")
        if not key:
            raise RuntimeError("GEMINI_API_KEY is required for Google provider")
        return ChatGoogleGenerativeAI(model=model, api_key=key, temperature=0.2)
    # Extendable: add 'openai', 'ollama'
    raise NotImplementedError(f"LLM provider '{provider}' not implemented")

def get_embeddings(provider: str, model: str, api_key: Optional[str] = None) -> Embeddings:
    if provider == "google":
        key = api_key or os.getenv("GEMINI_API_KEY")
        if not key:
            raise RuntimeError("GEMINI_API_KEY is required for Google provider")
        return GoogleGenerativeAIEmbeddings(model=model, google_api_key=key)
    raise NotImplementedError(f"Embedding provider '{provider}' not implemented")
