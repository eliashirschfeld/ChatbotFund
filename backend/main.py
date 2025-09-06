from fastapi import FastAPI
from langserve import add_routes
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
from langchain.schema.runnable import RunnableConfig
from typing import Dict, Any
from fastapi.responses import StreamingResponse
import json
import os

import faiss
from langchain_community.docstore.in_memory import InMemoryDocstore
from langchain_community.vectorstores import FAISS


load_dotenv()

# Access environment variables for langsmith tracing
os.environ["LANGSMITH_TRACING"] = os.getenv("LANGSMITH_TRACING", "true")
os.environ["LANGSMITH_API_KEY"] = os.getenv("LANGSMITH_API_KEY")

#if not os.environ.get("OPENAI_API_KEY"):
#  os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY", "")


if not os.environ.get("GOOGLE_API_KEY"):
  os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY", "")

from langchain_google_genai import GoogleGenerativeAIEmbeddings

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

embedding_dim = len(embeddings.embed_query("hello world"))
index = faiss.IndexFlatL2(embedding_dim)

vector_store = FAISS(
    embedding_function=embeddings,
    index=index,
    docstore=InMemoryDocstore(),
    index_to_docstore_id={},
)

app = FastAPI(title="LangChain Backend")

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

# --- Define chain ---
prompt = ChatPromptTemplate.from_messages([
    ("system", buffett_prompt_text),
    ("human", "{input}")
])

# Configure LLMs with streaming enabled
primary_llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash", 
    temperature=0.2,
    streaming=True
)
fallback_llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash-lite", 
    temperature=0.0,
    streaming=True
)

# Base chain
base_chain = prompt | primary_llm

chain = base_chain.with_fallbacks([prompt | fallback_llm])

# Custom configuration for streaming
def stream_config() -> RunnableConfig:
    return RunnableConfig(
        callbacks=None,
        tags=None,
        metadata=None,
        run_name=None
    )

# Modified route that supports streaming
@app.post("/chat/stream")
async def stream_chat(input: Dict[str, Any]):
    async def generate():
        try:
            async for chunk in chain.astream(
                input,
                config=stream_config(),
            ):
                if hasattr(chunk, 'content'):
                    # Convert chunk to JSON string and add newline as delimiter
                    yield json.dumps({'content': chunk.content}) + '\n'
        except Exception as e:
            yield json.dumps({'error': str(e)}) + '\n'

    return StreamingResponse(
        generate(), 
        media_type='text/event-stream'
    )
# Original CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Original routes
add_routes(app, chain, path="/chat", enable_feedback_endpoint=False)

@app.get("/healthz")
def health():
    return {"ok": True}