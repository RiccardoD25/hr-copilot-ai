import chromadb
from pathlib import Path
from knowledge import chunk_documents, get_embedding

DB_PATH = Path(__file__).parent / "chroma_db"

client = chromadb.PersistentClient(path=str(DB_PATH))

collection = client.get_or_create_collection(
    name="hr_policies",
    embedding_function=None
)

def index_documents():
    chunks = chunk_documents()

    for i, chunk in enumerate(chunks):
        embedding = get_embedding(
            "search_document: " + chunk["text"]
        )

        collection.upsert(
            ids=[f"chunk_{i}"],
            embeddings=[embedding],
            documents=[chunk["text"]],
            metadatas=[{"source": chunk["source"]}]
        )

    return collection.count()

def search_documents(question, top_k=3):
    query_embedding = get_embedding(
        "search_query: " + question
    )

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    return results
def build_rag_context(question):
    results = search_documents(question)
    context = ""

    for text, metadata in zip(
        results["documents"][0],
        results["metadatas"][0]
    ):
        context += f"Source: {metadata['source']}\n"
        context += f"{text}\n\n"

    return context