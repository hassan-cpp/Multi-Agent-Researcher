from fastapi import APIRouter, HTTPException

from app.models.schemas import ChatRequest, ChatResponse, ResumeRequest
from app.services.graph_runner import resume_turn, start_turn
from app.utils.logging import get_logger


router = APIRouter()
logger = get_logger(__name__)


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    try:
        return await start_turn(req.thread_id, req.message)
    except Exception as exc:
        logger.exception("chat failed: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/resume", response_model=ChatResponse)
async def resume(req: ResumeRequest) -> ChatResponse:
    try:
        return await resume_turn(req.thread_id, req.response)
    except Exception as exc:
        logger.exception("resume failed: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc))
