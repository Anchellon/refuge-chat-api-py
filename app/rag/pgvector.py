import asyncpg

from app.core.config import settings
from app.rag.embeddings import get_embeddings


async def get_pgvector_results(question: str) -> list[str]:
    embeddings = get_embeddings()
    query_vector = await embeddings.aembed_query(question)

    try:
        conn = await asyncpg.connect(
            host=settings.pgvector_host,
            port=settings.pgvector_port,
            database=settings.pgvector_db,
            user=settings.pgvector_user,
            password=settings.pgvector_password,
            timeout=5,
        )
    except Exception as e:
        raise RuntimeError(f"Could not connect to pgvector database: {e}")

    try:
        rows = await conn.fetch(
            f"""
            SELECT embedding_text
            FROM {settings.pgvector_table}
            ORDER BY embedding <=> $1::vector
            LIMIT 4
            """,
            str(query_vector),
        )
        return [row["embedding_text"] for row in rows]
    finally:
        await conn.close()
