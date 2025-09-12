from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
from typing import List
from pathlib import Path
import shutil, os, asyncio
from app.config import settings
from app.ingestion.pipeline import load_documents_from_paths
from app.vectorstores.faiss_store import FaissLlamaIndexStore
from app.vectorstores.weaviate_store import WeaviateLlamaIndexStore
from app.graph.graph import graph, vector_store

app = FastAPI(title="RAG + LangGraph + LlamaIndex + MCP (Prototype)")

Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
Path(settings.index_dir).mkdir(parents=True, exist_ok=True)

def get_store():
    if settings.vector_backend == "weaviate":
        return WeaviateLlamaIndexStore(settings.weaviate_endpoint)
    return FaissLlamaIndexStore(settings.index_dir)

@app.post("/ingest/upload")
async def upload(files: List[UploadFile] = File(...)):
    saved = []
    for f in files:
        dest = Path(settings.upload_dir) / f.filename
        with dest.open("wb") as w:
            shutil.copyfileobj(f.file, w)
        saved.append(f.filename)
    return {"ok": True, "saved": saved}

@app.post("/ingest/commit")
async def commit():
    # Load all files in the upload dir and add to current vector store
    paths = [p for p in Path(settings.upload_dir).glob("*") if p.is_file()]
    docs = load_documents_from_paths(paths)
    store = get_store()
    store.add_documents(docs)
    store.persist()
    return {"ok": True, "docs_added": len(docs)}

@app.post("/chat/query")
async def chat_query(question: str = Form(...)):
    # initial state
    state = {
        "question": question,
        "retrieved": [],
        "mcp_results": {},
        "answer": None,
        "file_context": None,
    }
    result = await graph.ainvoke(state)
    return {"ok": True, "answer": result.get("answer")}
