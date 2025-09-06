# app/retrieval.py
from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from .settings import settings
from .utils import get_vector_store

def build_query_engine(namespace: str):
    vector_store = get_vector_store(namespace)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    # pass embed model 
    embed = GoogleGenAIEmbedding(
        model=settings.EMBED_MODEL,
        api_key=settings.GOOGLE_API_KEY,
    )

    index = VectorStoreIndex.from_vector_store(
        vector_store,
        storage_context=storage_context,
        embed_model=embed,
    )

    # return a query engine directly
    return index.as_query_engine(similarity_top_k=6)
