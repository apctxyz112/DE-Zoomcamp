"""Local RAG utilities using Ollama + DuckDB as an embedded vector store."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import List, Tuple

import duckdb
import numpy as np
import requests

logger = logging.getLogger(__name__)

DEFAULT_RAG_DB = "/opt/airflow/data/rag_store.duckdb"


def get_ollama_base_url() -> str:
    return os.getenv("OLLAMA_BASE_URL", "http://ollama:11434").rstrip("/")


def chat_with_ollama(prompt: str, system_message: str | None = None, model: str | None = None) -> str:
    """Send a chat completion request to local Ollama."""
    base_url = get_ollama_base_url()
    chat_model = model or os.getenv("OLLAMA_CHAT_MODEL", "llama3.2:3b")

    messages = []
    if system_message:
        messages.append({"role": "system", "content": system_message})
    messages.append({"role": "user", "content": prompt})

    resp = requests.post(
        f"{base_url}/api/chat",
        json={"model": chat_model, "messages": messages, "stream": False},
        timeout=180,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"]


def embed_text_ollama(text: str, model: str | None = None) -> List[float]:
    """Generate an embedding vector using local Ollama."""
    base_url = get_ollama_base_url()
    embed_model = model or os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
    resp = requests.post(
        f"{base_url}/api/embeddings",
        json={"model": embed_model, "prompt": text},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["embedding"]


def chunk_markdown(text: str, chunk_size: int = 800, overlap: int = 150) -> List[str]:
    """Split markdown text into overlapping character chunks."""
    chunks: List[str] = []
    start = 0
    length = len(text)
    while start < length:
        end = min(start + chunk_size, length)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == length:
            break
        start = max(0, end - overlap)
    return chunks


def ingest_url_to_duckdb(
    url: str,
    db_path: str = DEFAULT_RAG_DB,
    *,
    text_start: str = "",
    text_end: str = "",
) -> int:
    """Fetch markdown/text from URL, chunk, embed via Ollama, and store in DuckDB."""
    os.makedirs(Path(db_path).parent, exist_ok=True)
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    text = resp.text
    if text_start:
        text = text[text.index(text_start):]
    if text_end:
        text = text[:text.index(text_end)]
    chunks = chunk_markdown(text)

    con = duckdb.connect(db_path)
    con.execute(
        """
        CREATE OR REPLACE TABLE rag_documents (
            chunk_id INTEGER,
            source_url VARCHAR,
            content VARCHAR,
            embedding DOUBLE[]
        );
        """
    )

    for idx, chunk in enumerate(chunks):
        vec = embed_text_ollama(chunk)
        con.execute(
            "INSERT INTO rag_documents VALUES (?, ?, ?, ?)",
            [idx, url, chunk, vec],
        )

    con.close()
    logger.info("Ingested %d chunks from %s into %s", len(chunks), url, db_path)
    return len(chunks)


def retrieve_top_k(query: str, top_k: int = 4, db_path: str = DEFAULT_RAG_DB) -> List[Tuple[str, float]]:
    """Retrieve top-k most similar chunks from DuckDB using cosine similarity."""
    query_vec = np.array(embed_text_ollama(query), dtype=np.float64)
    query_norm = np.linalg.norm(query_vec)

    con = duckdb.connect(db_path, read_only=True)
    rows = con.execute("SELECT content, embedding FROM rag_documents").fetchall()
    con.close()

    scored: List[Tuple[str, float]] = []
    for content, emb in rows:
        doc_vec = np.array(emb, dtype=np.float64)
        denom = query_norm * np.linalg.norm(doc_vec)
        score = float(np.dot(query_vec, doc_vec) / denom) if denom > 0 else 0.0
        scored.append((content, score))

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_k]
