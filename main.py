
from fastapi import FastAPI
from pydantic import BaseModel
import requests
from vector_store import build_rag_context

app = FastAPI(
    title="HR Copilot AI",
    version="0.1.0"
)

@app.get("/")
def home():
    return {
        "application": "HR Copilot AI",
        "status": "online"
    }
@app.get("/health")
def health_check():
    return {"status": "healthy"}

class Question(BaseModel):
    question: str


@app.post("/ask")
def ask_hr(request: Question):
    context = build_rag_context(request.question)

    prompt = f"""
You are an HR assistant for Horizon Technologies.

Answer questions using only the company policies below.
If the information is unavailable, say so.
Include the source filename in your answer.

Company policies:
{context}

Employee question:
{request.question}
"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3.2:3b",
            "prompt": prompt,
            "stream": False
        },
        timeout=120
    )

    response.raise_for_status()
    result = response.json()

    return {
        "question": request.question,
        "answer": result["response"]
    }
