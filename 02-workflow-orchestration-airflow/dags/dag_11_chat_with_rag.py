"""
DAG 11: Chat WITH RAG (Local Ollama + DuckDB Vector Store).
1. Ingests Apache Airflow 2.10 release notes from GitHub.
2. Generates embeddings with Ollama (nomic-embed-text) and stores them in DuckDB.
3. Retrieves top-k relevant chunks via cosine similarity and generates a grounded answer.
"""

from __future__ import annotations

import logging
from datetime import datetime

from airflow.decorators import dag, task

from scripts.rag_utils import chat_with_ollama, ingest_url_to_duckdb, retrieve_top_k

logger = logging.getLogger(__name__)

AIRFLOW_210_RELEASE_URL = (
    "https://raw.githubusercontent.com/apache/airflow/2.10.3/RELEASE_NOTES.rst"
)


@dag(
    dag_id="11_chat_with_rag",
    description="RAG pipeline using Ollama embeddings + DuckDB vector store.",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["zoomcamp", "lesson-16", "ai", "rag", "duckdb", "ollama"],
)
def chat_with_rag_dag():
    @task
    def ingest_docs() -> int:
        count = ingest_url_to_duckdb(
            AIRFLOW_210_RELEASE_URL,
            text_start="Airflow 2.10.3 (2024-11-04)",
            text_end="Airflow 2.9.3 (2024-07-15)",
        )
        logger.info("Ingested %d chunks into DuckDB RAG store.", count)
        return count

    @task
    def answer_with_rag(_chunk_count: int) -> str:
        query = (
            "Which new features were released in Apache Airflow 2.10? "
            "Please list at least 5 major features with brief descriptions."
        )
        results = retrieve_top_k(query=query, top_k=4)
        context_block = "\n\n---\n\n".join(chunk for chunk, _score in results)

        system_msg = (
            "You are a helpful data engineering assistant. "
            "Answer ONLY using the provided release notes context. "
            "If the context does not contain the answer, say so clearly."
        )
        augmented_prompt = f"Context:\n{context_block}\n\nQuestion:\n{query}"
        answer = chat_with_ollama(prompt=augmented_prompt, system_message=system_msg)
        logger.info("=== Response WITH RAG (DuckDB + Ollama) ===\n%s", answer)
        return answer

    chunks = ingest_docs()
    answer_with_rag(chunks)


chat_with_rag_dag()
