# app/bootstrap.py
from llama_index.core import Settings as LISettings
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.llms.google_genai import GoogleGenAI
from .settings import settings

# Embeddings
LISettings.embed_model = GoogleGenAIEmbedding(
    model=settings.EMBED_MODEL,
    api_key=settings.GOOGLE_API_KEY,
)

# LLM
LISettings.llm = GoogleGenAI(
    model=settings.LLM_MODEL,
    api_key=settings.GOOGLE_API_KEY,
)

embeddings = LISettings.embed_model.get_text_embedding("Google Gemini Embeddings.")
print(f"LlamaIndex embed model set to GoogleGenAIEmbedding {len(embeddings)}")