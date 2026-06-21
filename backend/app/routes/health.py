from fastapi import APIRouter

from app.config import settings


router = APIRouter()


@router.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "llm_provider": settings.llm_provider,
        "tavily_configured": bool(settings.tavily_api_key),
        "llm_configured": bool(
            settings.anthropic_api_key
            if settings.llm_provider == "anthropic"
            else settings.openai_api_key
        ),
    }
