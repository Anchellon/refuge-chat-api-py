from app.rag.pgvector import get_pgvector_results


async def retrieve(question: str) -> list[str]:
    return await get_pgvector_results(question)
