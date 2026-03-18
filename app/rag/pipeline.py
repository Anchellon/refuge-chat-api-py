from typing import AsyncGenerator

from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.llm.factory import get_llm
from app.rag.search import retrieve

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
    docs = await retrieve(question)
    context = "\n\n".join(docs)

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        MessagesPlaceholder("chat_history"),
        ("human", "{question}"),
    ])

    llm = get_llm(provider)
    chain = prompt | llm

    async for chunk in chain.astream({
        "context": context,
        "question": question,
        "chat_history": _build_history(chat_history),
    }):
        if chunk.content:
            yield chunk.content
