from typing import Any, Dict, List

from .config import settings
from .vector_store import VectorStore
from langchain_groq import ChatGroq
import os
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    groq_api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.3
)
def answer_question(question: str, project: str = None, top_k: int = 5):

    project_name = project or settings.default_project
    store = VectorStore(project_name)
    retrieved = store.query(question, top_k=top_k)

    if not retrieved:
        return {
            "answer": "No relevant document content was found for this question.",
            "sources": [],
            "retrieval_count": 0
        }

    context = "\n\n".join([doc.get("content", "")[:400] for doc in retrieved[:2]])

    prompt = f"""
Answer the question based ONLY on the context below.

Context:
{context}

Question:
{question}

Give a clear and concise answer.
"""

    response = llm.invoke(prompt)
    answer = response.content

    sources = []

    for doc in retrieved:
        sources.append({
            "source": doc["metadata"].get("source"),
            "chunk_index": doc["metadata"].get("chunk_index"),
            "distance": doc.get("distance")
        })

    return {
        "answer": answer,
        "sources": sources,
        "retrieval_count": len(retrieved)
    }
def retrieve_context(topic: str, project: str = None, top_k: int = 5) -> str:
    """
    Lightweight helper used by the LangGraph RAG node.
    Returns a single string of retrieved context, or empty string if nothing found.
    """
    payload = answer_question(topic, project=project, top_k=top_k)
    if payload["retrieval_count"] == 0:
        return ""
    return payload["answer"]
