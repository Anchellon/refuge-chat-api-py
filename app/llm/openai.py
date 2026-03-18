from langchain_openai import ChatOpenAI

from app.core.config import settings


def get_openai_llm() -> ChatOpenAI:
    return ChatOpenAI(
        api_key=settings.openai_api_key,
        model=settings.openai_model,
    )
