"""
DAG 10: Chat WITHOUT RAG (Local Ollama).
Demonstrates LLM limitations/hallucinations when asked about recent software releases
without retrieval-augmented context.
"""

from __future__ import annotations

import logging
from datetime import datetime

from airflow.decorators import dag, task

from scripts.rag_utils import chat_with_ollama

logger = logging.getLogger(__name__)


@dag(
    dag_id="10_chat_without_rag",
    description="Query local Ollama LLM WITHOUT RAG context to observe hallucinations.",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["zoomcamp", "lesson-16", "ai", "ollama"],
)
def chat_without_rag_dag():
    @task
    def ask_without_rag() -> str:
        prompt = (
            "Which new features were released in Apache Airflow 2.10? "
            "Please list at least 5 major features with brief descriptions."
        )
        answer = chat_with_ollama(prompt=prompt)
        logger.info("=== Response WITHOUT RAG ===\n%s", answer)
        return answer

    ask_without_rag()


chat_without_rag_dag()
