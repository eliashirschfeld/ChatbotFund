# Placeholder adapter. Ready to be implemented later.
from typing import List
from llama_index.core import VectorStoreIndex, StorageContext, Document
from llama_index.vector_stores.weaviate import WeaviateVectorStore
import weaviate

class WeaviateLlamaIndexStore:
    def __init__(self, endpoint: str):
        self.client = weaviate.Client(endpoint)
        self._vector_store = WeaviateVectorStore(self.client, class_prefix="RagDoc")
        storage_context = StorageContext.from_defaults(vector_store=self._vector_store)
        self._index = VectorStoreIndex([], storage_context=storage_context)

    def add_documents(self, documents: List[Document]) -> None:
        self._index.insert_nodes(self._index.service_context.node_parser.get_nodes_from_documents(documents))

    def as_retriever(self, top_k: int = 4):
        return self._index.as_retriever(similarity_top_k=top_k)

    def persist(self) -> None:
        # Weaviate persists itself
        pass
