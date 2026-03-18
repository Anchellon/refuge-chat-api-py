from fastapi import APIRouter
import httpx

from app.core.config import settings

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def health_check():
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{settings.ollama_base_url}/api/tags", timeout=5)
            ollama_ok = response.status_code == 200
    except Exception:
        ollama_ok = False

    return {
        "status": "ok" if ollama_ok else "degraded",
        "ollama": {
            "reachable": ollama_ok,
            "base_url": settings.ollama_base_url,
            "model": settings.ollama_model,
            "embedding_model": settings.ollama_embedding_model,
        },
    }


@router.get("/models")
async def list_models():
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{settings.ollama_base_url}/api/tags", timeout=5)
            response.raise_for_status()
            return response.json()
    except Exception:
        return {"models": [], "error": "Ollama is not reachable"}
