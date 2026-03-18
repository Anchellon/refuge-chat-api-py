import logging
from typing import AsyncGenerator

from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.llm.factory import get_llm
from app.rag.search import retrieve

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are a helpful assistant. Use the following context to answer the user's question. "
    "If the answer is not in the context, say you don't know.\n\n"
    "Context:\n{context}"
)


def _build_history(messages: list[dict]) -> list[HumanMessage | AIMessage]:
    result = []
    for msg in messages:
        if msg["role"] == "user":
            result.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            result.append(AIMessage(content=msg["content"]))
    return result


async def stream_response(
    question: str,
    chat_history: list[dict],
    provider: str = "ollama",
) -> AsyncGenerator[str, None]:
    logger.info(f"🔍 Retrieving docs for: \"{question[:80]}\"")
    docs = await retrieve(question)
    logger.info(f"📄 Retrieved {len(docs)} docs")
    context = "\n\n".join(docs)

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        MessagesPlaceholder("chat_history"),
        ("human", "{question}"),
    ])

    logger.info(f"🤖 Using LLM provider: {provider}")
    llm = get_llm(provider)
    chain = prompt | llm

    logger.info("🌊 Starting LLM stream...")
    async for chunk in chain.astream({
        "context": context,
        "question": question,
        "chat_history": _build_history(chat_history),
    }):
        if chunk.content:
            yield chunk.content
