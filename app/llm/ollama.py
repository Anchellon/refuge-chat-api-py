from langchain_ollama import ChatOllama

from app.core.config import settings


def get_ollama_llm() -> ChatOllama:
    return ChatOllama(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
    )
