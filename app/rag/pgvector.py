import logging

import asyncpg

from app.core.config import settings
from app.rag.embeddings import get_embeddings

logger = logging.getLogger(__name__)


async def get_pgvector_results(question: str) -> list[str]:
    logger.info("🔢 Generating embedding for query...")
    embeddings = get_embeddings()
    query_vector = await embeddings.aembed_query(question)
    logger.info(f"✓ Embedding generated (dim: {len(query_vector)})")

    logger.info(f"🐘 Connecting to pgvector at {settings.pgvector_host}:{settings.pgvector_port}/{settings.pgvector_db}")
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

    logger.info(f"✓ Connected. Querying {settings.pgvector_table}...")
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
        logger.info(f"✓ Query returned {len(rows)} rows")
        return [row["embedding_text"] for row in rows]
    finally:
        await conn.close()
