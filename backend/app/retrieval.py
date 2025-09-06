from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.llms.google_genai import GoogleGenAI
from .settings import settings
from .utils import get_vector_store

def build_query_engine(namespace: str):
    vector_store = get_vector_store(namespace)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    embed = GoogleGenAIEmbedding(model=settings.EMBED_MODEL, api_key=settings.GOOGLE_API_KEY)
    llm = GoogleGenAI(model=settings.LLM_MODEL, api_key=settings.GOOGLE_API_KEY)

    index = VectorStoreIndex.from_vector_store(
        vector_store,
        storage_context=storage_context,
        embed_model=embed,
        llm=llm,       
    )
    return index.as_query_engine(similarity_top_k=6)
