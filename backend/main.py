from fastapi import FastAPI
from langserve import add_routes
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langserve import add_routes

load_dotenv()

app = FastAPI(title="LangChain Backend")

# --- Define chain ---
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a concise, helpful assistant."),
    ("human", "{input}")
])

primary_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.2)
fallback_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.0)

# Base chain
base_chain = prompt | primary_llm

chain = base_chain.with_fallbacks([prompt | fallback_llm])

# allow your frontend origin(s)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],   # or ["POST", "OPTIONS"]
    allow_headers=["*"],
)

# ... define prompt/llm/chain
add_routes(app, chain, path="/chat", enable_feedback_endpoint=False)

@app.get("/healthz")
def health():
    return {"ok": True}
