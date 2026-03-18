from langchain_anthropic import ChatAnthropic

from app.core.config import settings


def get_anthropic_llm() -> ChatAnthropic:
    return ChatAnthropic(
        api_key=settings.anthropic_api_key,
        model=settings.anthropic_model,
    )
