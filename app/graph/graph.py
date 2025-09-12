from typing import Dict, Any
from langgraph.graph import StateGraph, END
from app.graph.state import GraphState
from app.graph.nodes import router_node, retrieve_node, mcp_node, answer_node
from app.config import settings
from app.models import get_embeddings
from app.vectorstores.faiss_store import FaissLlamaIndexStore
from app.vectorstores.weaviate_store import WeaviateLlamaIndexStore
from app.rag.retriever import as_retriever
from langchain_google_genai import GoogleGenerativeAI, GoogleGenerativeAIEmbeddings

# build vector store
def get_vector_store():
    if settings.vector_backend == "weaviate":
        return WeaviateLlamaIndexStore(settings.weaviate_endpoint)
    return FaissLlamaIndexStore(settings.index_dir)

embed = GoogleGenerativeAIEmbeddings(model=settings.embedding_model, api_key=settings.gemini_api_key)
llm = GoogleGenerativeAI(model=settings.llm_model, api_key=settings.gemini_api_key)

vector_store = get_vector_store()
retriever = as_retriever(vector_store, top_k=4)

graph_builder = StateGraph(GraphState)

# nodes
graph_builder.add_node("router", router_node)
graph_builder.add_node("retrieve", lambda s: retrieve_node(s, retriever))
graph_builder.add_node("mcp", lambda s, fields: mcp_node(s, fields))
graph_builder.add_node("answer", answer_node)

# edges
def decide_mcp(state: Dict[str, Any]) -> str:
    return "mcp" if state.get("needs_mcp") else "answer"

graph_builder.set_entry_point("retrieve")
graph_builder.add_edge("retrieve", "router")
graph_builder.add_conditional_edges("router", decide_mcp, {"mcp": "mcp", "answer": "answer"})
graph_builder.add_edge("mcp", "answer")
graph_builder.add_edge("answer", END)

graph = graph_builder.compile()
