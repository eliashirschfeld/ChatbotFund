from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Any, Dict
import json, tempfile, os

from . import bootstrap              # ensure LISettings is set early
from .settings import settings
from .ingestion import index_documents
from .retrieval import build_query_engine
from .utils import close_weaviate_client

app = FastAPI(title="Agentic Backend")

@app.on_event("shutdown")
async def _close_clients():
    close_weaviate_client()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    namespace: str | None = None

@app.post("/chat")
async def chat(req: ChatRequest):
    ns = req.namespace or settings.DEFAULT_NAMESPACE
    qe = build_query_engine(ns)
    answer = qe.query(req.message)
    sources = "\n\n".join([f"Source: {s.node.metadata.get('source','unknown')}" for s in answer.source_nodes])
    return {"answer": f"{answer.response}\n\n{sources}", "namespace": ns}

# --- Streaming ---
from langchain_core.runnables import RunnableConfig
def stream_config() -> RunnableConfig:
    return RunnableConfig(callbacks=None, tags=None, metadata=None, run_name=None)

@app.post("/chat/stream")
async def stream_chat(input: Dict[str, Any]):
    ns = (input.get("namespace") or settings.DEFAULT_NAMESPACE)
    question = input.get("message") or ""

    qe = build_query_engine(ns)
    ctx = qe.query(question)
    sources = "\n\n".join([f"Source: {s.node.metadata.get('source','unknown')}" for s in ctx.source_nodes])

    from langchain_google_genai import ChatGoogleGenerativeAI
    llm = ChatGoogleGenerativeAI(model=settings.LLM_MODEL, api_key=settings.GOOGLE_API_KEY)

    system = {"role": "system", "content": "You are a careful assistant. Use CONTEXT when helpful and cite sources if provided."}
    user = {"role": "user", "content": f"Question: {question}\n\nCONTEXT (optional):\n{ctx.response}\n\n{sources}"}

    async def generate():
        try:
            async for chunk in llm.astream([system, user], config=stream_config()):
                if hasattr(chunk, "content") and chunk.content:
                    yield json.dumps({"content": chunk.content}) + "\n"
        except Exception as e:
            yield json.dumps({"error": str(e)}) + "\n"

    return StreamingResponse(generate(), media_type="text/event-stream")

@app.post("/ingest")
async def ingest(namespace: str = Form(None), files: list[UploadFile] = File(...)):
    ns = namespace or settings.DEFAULT_NAMESPACE
    tmp_paths = []
    try:
        for f in files:
            suffix = os.path.splitext(f.filename)[1]
            fd, path = tempfile.mkstemp(suffix=suffix)
            with os.fdopen(fd, "wb") as out:
                out.write(await f.read())
            tmp_paths.append(path)
        n = index_documents(tmp_paths, namespace=ns)
        return {"namespace": ns, "chunks_indexed": n}
    finally:
        for p in tmp_paths:
            try: os.remove(p)
            except Exception: pass


@app.get("/healthz")
def health():
    return {"ok": True}