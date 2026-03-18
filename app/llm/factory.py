from langchain_core.language_models.chat_models import BaseChatModel

from app.llm.ollama import get_ollama_llm
from app.llm.anthropic import get_anthropic_llm
from app.llm.openai import get_openai_llm

_PROVIDERS = {
    "ollama": get_ollama_llm,
    "anthropic": get_anthropic_llm,
    "openai": get_openai_llm,
}


def get_llm(provider: str = "ollama") -> BaseChatModel:
    factory = _PROVIDERS.get(provider)
    if not factory:
        raise ValueError(f"Unknown provider '{provider}'. Choose from: {list(_PROVIDERS.keys())}")
    return factory()
