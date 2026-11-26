import os
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

app = FastAPI(title="Nova AI Chat API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=12000)

class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1, max_length=40)
    model: str = "openai/gpt-oss-20b"

class ChatResponse(BaseModel):
    reply: str
    model: str

ALLOWED_MODELS = {
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
}

@app.get("/")
def root():
    return {"message": "Nova AI API is running", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY is missing in the backend .env file.")

    if request.model not in ALLOWED_MODELS:
        raise HTTPException(status_code=400, detail="That model is not enabled in this starter app.")

    try:
        client = Groq(api_key=api_key)
        messages = [
            {
                "role": "system",
                "content": (
                    "You are Nova, a friendly, accurate AI assistant. "
                    "Explain technical topics in beginner-friendly language when useful. "
                    "Use readable Markdown and ask a short clarification when needed."
                ),
            }
        ]
        messages.extend([m.model_dump() for m in request.messages])

        completion = client.chat.completions.create(
            model=request.model,
            messages=messages,
            temperature=0.7,
            max_completion_tokens=2048,
        )
        reply = completion.choices[0].message.content or "I couldn't generate a response."
        return ChatResponse(reply=reply, model=request.model)
    except Exception as exc:
        # Avoid returning secret values or internal environment details.
        raise HTTPException(status_code=502, detail=f"Groq request failed: {type(exc).__name__}") from exc
