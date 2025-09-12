from typing import List, Any
from llama_index.core import VectorStoreIndex, StorageContext, Document
from llama_index.vector_stores.faiss import FaissVectorStore
import faiss, os, pickle

class FaissLlamaIndexStore:
    def __init__(self, index_dir: str):
        self.index_dir = index_dir
        os.makedirs(index_dir, exist_ok=True)
        self.faiss_index_path = os.path.join(index_dir, "faiss.index")
        self.docstore_path = os.path.join(index_dir, "docstore.pkl")
        self._faiss = None
        self._docstore_docs = []  # persisted separately
        self._index = None

        if os.path.exists(self.faiss_index_path):
            self._faiss = faiss.read_index(self.faiss_index_path)
        if os.path.exists(self.docstore_path):
            with open(self.docstore_path, "rb") as f:
                self._docstore_docs = pickle.load(f)

        self._vector_store = FaissVectorStore(faiss_index=self._faiss)
        storage_context = StorageContext.from_defaults(vector_store=self._vector_store)
        # reconstruct index from stored docs (OK for small protos)
        if self._docstore_docs:
            self._index = VectorStoreIndex.from_documents(self._docstore_docs, storage_context=storage_context)
        else:
            # build an empty index
            self._index = VectorStoreIndex([], storage_context=storage_context)

    def add_documents(self, documents: List[Document]) -> None:
        self._index.insert_nodes(self._index.service_context.node_parser.get_nodes_from_documents(documents))
        # also keep raw docs for re-creation
        self._docstore_docs.extend(documents)

    def as_retriever(self, top_k: int = 4):
        return self._index.as_retriever(similarity_top_k=top_k)

    def persist(self) -> None:
        # persist FAISS
        faiss.write_index(self._vector_store.faiss_index, self.faiss_index_path)
        # persist docstore as a pickle for simplicity
        with open(self.docstore_path, "wb") as f:
            pickle.dump(self._docstore_docs, f)
