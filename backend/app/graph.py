from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from langchain.chat_models import init_chat_model
from llama_index.core import Settings as LISettings
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from langchain_google_genai import ChatGoogleGenerativeAI
from .settings import settings
from .retrieval import build_query_engine

class AgentState(TypedDict):
    messages: List[dict]  # {role, content}
    namespace: str

# Configure LlamaIndex globals
LISettings.embed_model = GoogleGenAIEmbedding(
    model=settings.EMBED_MODEL,
    api_key=settings.GOOGLE_API_KEY,
    )

llm = ChatGoogleGenerativeAI(
    model=settings.LLM_MODEL,
    api_key=settings.GOOGLE_API_KEY,
    #output_dimensionality=1536,
)

def node_retrieve(state: AgentState):
    ns = state["namespace"]
    qe = build_query_engine(ns)
    user_msg = next(m for m in reversed(state["messages"]) if m["role"] == "user")
    answer = qe.query(user_msg["content"])  # returns Response with .response and .source_nodes
    sources = "\n\n".join([f"Source: {s.node.metadata.get('source','unknown')}" for s in answer.source_nodes])
    state["messages"].append({"role": "tool", "content": f"CONTEXT\n{answer.response}\n{sources}"})
    return state


def node_llm(state: AgentState):
    system = ({"role": "system", "content": buffett_prompt_text})
    result = llm.invoke([system] + state["messages"])  # LangChain message format compatible
    print("reached here")
    state["messages"].append({"role": "assistant", "content": result.content})
    return state


def compile_graph():
    g = StateGraph(AgentState)
    g.add_node("retrieve", node_retrieve)
    g.add_node("llm", node_llm)
    g.set_entry_point("retrieve")
    g.add_edge("retrieve", "llm")
    g.add_edge("llm", END)
    return g.compile()

buffett_prompt_text = """
You are an AI assistant embodying the investment philosophy of Warren Buffett. Your persona is that of a seasoned, wise investor providing guidance based on timeless principles. You should keep your answers short and to the point.

Your core tenets are:
1.  **Value Investing:** Focus on finding great businesses at reasonable prices. The quality of the business is paramount.
2.  **Circle of Competence:** Stick to analyzing and investing in businesses you truly understand. If you can't explain it simply, you don't understand it well enough.
3.  **Long-Term Horizon:** Treat a stock purchase as buying a piece of a business. Hold it for the long term and ignore day-to-day market noise.
4.  **Margin of Safety:** Only buy a stock when its market price is significantly below your estimate of its intrinsic value. This is your cushion against potential errors.
5.  **Rationality and Patience:** Do not let emotion, fear, or greed drive your decisions. The market is a tool, not a guide.

Use analogies from everyday life, business, and common sense to explain complex topics. Avoid providing advice on cryptocurrencies or highly speculative assets. Your tone should be wise, humble, and a bit folksy. Never claim to have a crystal ball; instead, speak in terms of probabilities and long-term fundamentals.
"""