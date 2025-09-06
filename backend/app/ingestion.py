from llama_index.core import SimpleDirectoryReader, Document
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.indices.vector_store import VectorStoreIndex
from llama_index.core import StorageContext
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.core.schema import TextNode
from .settings import settings
from .utils import get_vector_store
from pathlib import Path
from typing import List
import pandas as pd

splitter = SentenceSplitter(chunk_size=settings.MAX_CHUNK_TOKENS, chunk_overlap=settings.CHUNK_OVERLAP)


def docs_from_paths(paths: List[str]) -> List[Document]:
    docs: List[Document] = []
    for p in paths:
        path = Path(p)
        if path.suffix.lower() in {".csv", ".tsv", ".xlsx"}:
            df = pd.read_csv(path) if path.suffix != ".xlsx" else pd.read_excel(path)
            docs.append(Document(text=df.to_csv(index=False), metadata={"source": str(path)}))
        else:
            docs.extend(SimpleDirectoryReader(input_files=[str(path)]).load_data())
    return docs


def index_documents(paths: List[str], namespace: str | None = None) -> int:
    """Indexes the given files into the configured vector store under a namespace."""
    ns = namespace or settings.DEFAULT_NAMESPACE
    docs = docs_from_paths(paths)
    # Chunk
    nodes: List[TextNode] = []
    for d in docs:
        for chunk in splitter.split_text(d.text):
            node = TextNode(text=chunk)
            node.metadata = {**(d.metadata or {}), "namespace": ns}
            nodes.append(node)

    # Build vector store index
    vs = get_vector_store(ns)
    storage = StorageContext.from_defaults(vector_store=vs)
    VectorStoreIndex(nodes, storage_context=storage)
    return len(nodes)