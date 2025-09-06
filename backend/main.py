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

load_dotenv()

app = FastAPI(title="LangChain Backend")

# --- Define chain ---
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an AI assistant"),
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