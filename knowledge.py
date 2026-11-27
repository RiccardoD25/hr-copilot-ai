from pathlib import Path
import requests

DOCUMENTS_DIR = Path(__file__).parent / "documents"


def load_documents():
    documents = {}

    for file in DOCUMENTS_DIR.glob("*.txt"):
        documents[file.name] = file.read_text(encoding="utf-8")

    return documents

def build_context():
    documents = load_documents()
    context = ""

    for filename, content in documents.items():
        context += f"Source: {filename}\n"
        context += f"{content}\n\n"

    return context

def chunk_documents():
    documents = load_documents()
    chunks = []

    for filename, content in documents.items():
        paragraphs = content.split("\n\n")

        for paragraph in paragraphs:
            if paragraph.strip():
                chunks.append({
                    "source": filename,
                    "text": paragraph.strip()
                })

    return chunks

def get_embedding(text):
    response = requests.post(
        "http://localhost:11434/api/embed",
        json={
            "model": "nomic-embed-text",
            "input": text
        },
        timeout=120
    )

    response.raise_for_status()
    return response.json()["embeddings"][0]