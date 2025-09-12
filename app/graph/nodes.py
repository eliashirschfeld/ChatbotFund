from typing import List, Dict, Any
import re, json, asyncio
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from app.models import get_llm
from app.config import settings
from app.mcp.tools import extract_pdf_values

# Router: decide if we should call MCP for specific fields
MCP_ROUTER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You are a router that decides whether the user's question requests specific structured values from a PDF (like invoice number/date/total). Respond with compact JSON only."),
    ("human", "Question: {question}\nIf specific values are asked, set needs_mcp=true and include a 'fields' array and 'file_hint' if a filename appears. Otherwise needs_mcp=false. JSON keys: needs_mcp, fields, file_hint.")
])

async def router_node(state) -> dict:
    llm = get_llm(settings.llm_provider, settings.llm_model, settings.gemini_api_key)
    chain = MCP_ROUTER_PROMPT | llm | StrOutputParser()
    raw = await chain.ainvoke({"question": state["question"]})
    try:
        data = json.loads(raw)
    except Exception:
        data = {"needs_mcp": False, "fields": [], "file_hint": None}
    state["file_context"] = (data.get("file_hint") or "").strip() or None
    return {"needs_mcp": bool(data.get("needs_mcp")), "fields": data.get("fields", [])}

# Retrieval node
async def retrieve_node(state, retriever) -> dict:
    nodes = await retriever.aretrieve(state["question"])
    texts = [n.get_content(metadata_mode="all") for n in nodes]  # LlamaIndex Node-like
    return {"retrieved": texts}

# Optional MCP call
async def mcp_node(state, fields: List[str]) -> dict:
    file_name = state.get("file_context") or ""
    if file_name:
        values = await extract_pdf_values(file_name, fields)
    else:
        # Try a heuristic: look for 'invoice' filename in retrieved context
        values = {}
        candidates = []
        for t in state.get("retrieved", []):
            m = re.search(r"source':\s*'([^']+\.pdf)'", str(t))
            if m:
                candidates.append(m.group(1))
        if candidates:
            values = await extract_pdf_values(candidates[0], fields)
    return {"mcp_results": values}

# Synthesis node: write final answer
ANSWER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You answer using the provided context. If MCP results exist, merge them. Be concise and cite the source filenames in-text if available in metadata."),
    ("human", "Question: {question}\n\nContext (top chunks):\n{context}\n\nMCP Results (if any):\n{mcp}\n\nWrite the answer:")
])

async def answer_node(state) -> dict:
    llm = get_llm(settings.llm_provider, settings.llm_model, settings.gemini_api_key)
    context = "\n---\n".join(state.get("retrieved", [])[:4])
    mcp = json.dumps(state.get("mcp_results") or {}, ensure_ascii=False)
    chain = ANSWER_PROMPT | llm | StrOutputParser()
    answer = await chain.ainvoke({"question": state["question"], "context": context, "mcp": mcp})
    return {"answer": answer}
