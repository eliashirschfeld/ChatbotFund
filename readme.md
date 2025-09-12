# RAG + LangGraph + LlamaIndex + MCP (local prototype)

This is a minimal, modular local prototype. It supports:
- Upload & ingest of PDF/CSV/Excel
- FAISS vector store (default), switchable to Weaviate later
- LangGraph pipeline with optional MCP call for "specific values" in PDFs
- Dev-friendly: simple FastAPI API + LangGraph graph; use LangGraph CLI for a playground

> **Local only**: all services run locally via Docker. The LLM/embedding models call out to the provider API (Gemini by default).

---

## 1) Prereqs

- Docker + Docker Compose
- Python 3.11+ (optional if you want to run without Docker)
- A model API key (default: Google Gemini). Set `GEMINI_API_KEY` in `.env`

## 2) Setup

```bash
cp .env.example .env
# edit .env and set GEMINI_API_KEY
docker compose up --build
```

The API will be on http://localhost:8000 (docs at `/docs`). MCP PDF extractor at http://localhost:8081.

> **Weaviate (optional)**: start with the profile when you want to try it:
```bash
docker compose --profile weaviate up -d weaviate
# then set VECTOR_BACKEND=weaviate in .env and restart the api
```

## 3) Ingest data

Use the API docs:

- Open http://localhost:8000/docs
- `POST /ingest/upload` — upload one or more files (PDF/CSV/XLSX)
- `POST /ingest/commit` — build/update the vector index from uploaded files

Uploads are stored in `./data/uploads`, FAISS index at `./data/index`.

## 4) Query via LangGraph pipeline

- `POST /chat/query` with JSON:
```json
{"question": "What is the invoice number in Acme invoice PDF?"}
```
The graph retrieves context and, if needed, calls the MCP PDF server to extract structured values (invoice number/date/total, etc.).

## 5) LangGraph Playground (dev)

Install the CLI on your host (outside Docker) or inside the `api` container:
```bash
# on host
pip install -U langgraph-cli

# run the local dev playground against the exported graph
langgraph dev -m app.graph.graph:graph
```
It will start a local UI for stepping through nodes.

## 6) Switching vector backends

By default: `VECTOR_BACKEND=faiss`.

- To try Weaviate:
  - `docker compose --profile weaviate up -d weaviate`
  - Set `VECTOR_BACKEND=weaviate` and `WEAVIATE_ENDPOINT=http://weaviate:8080` in `.env`
  - Restart the API container

## 7) Testing MCP integration

1. Upload a PDF invoice into the system (`/ingest/upload`).
2. Ask: `"Extract the invoice number and invoice date from <filename>."`
3. The graph will detect structured-value intent and call the MCP pdf extractor (HTTP demo).

## 8) Run without Docker (optional)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r docker/api/requirements.txt
export $(grep -v '^#' .env | xargs)
uvicorn app.api.server:app --reload
```

## 9) Minimal tests

```bash
docker compose exec api pytest -q
```

---

### Notes

- The MCP server here is a minimal HTTP implementation to simulate external tools; you can replace it with a real MCP server. The client is pluggable.
- Code is structured to let you easily swap LLM/embeddings and vector backends.
