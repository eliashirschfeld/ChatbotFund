from typing import List
from llama_index.core import Document

# thin wrapper to type-hint return
def as_retriever(vector_store, top_k: int = 4):
    return vector_store.as_retriever(top_k)
