from typing import Optional

from langchain_core.messages import HumanMessage

from app.graph import graph
from app.models.schemas import ChatResponse
from app.utils.logging import get_logger


logger = get_logger(__name__)

_PAUSE_NODE = "ask_user"


def _config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def _snapshot(thread_id: str):
    return graph.get_state(_config(thread_id))


def _is_paused(thread_id: str) -> bool:
    snap = _snapshot(thread_id)
    return _PAUSE_NODE in (snap.next or ())


def _clarification_question(thread_id: str) -> Optional[str]:
    snap = _snapshot(thread_id)
    return (snap.values or {}).get("clarification_question")


def _format(thread_id: str, result: Optional[dict]) -> ChatResponse:
    if _is_paused(thread_id):
        question = _clarification_question(thread_id) or "Could you clarify your question?"
        return ChatResponse(
            thread_id=thread_id, type="clarification", content=question, sources=[]
        )
    result = result or {}
    return ChatResponse(
        thread_id=thread_id,
        type="message",
        content=result.get("final_response") or "(no response produced)",
        sources=result.get("sources") or [],
    )


async def start_turn(thread_id: str, message: str) -> ChatResponse:
    initial = {
        "current_query": message,
        "messages": [HumanMessage(content=message)],
        "retry_count": 0,
        "missing_areas": [],
        "clarity_status": None,
        "clarification_question": None,
        "research_findings": None,
        "confidence_score": None,
        "sources": [],
        "validation_result": None,
        "final_response": None,
    }
    logger.info("start_turn thread=%s", thread_id)
    result = await graph.ainvoke(initial, config=_config(thread_id))
    return _format(thread_id, result)


async def resume_turn(thread_id: str, response: str) -> ChatResponse:
    logger.info("resume_turn thread=%s", thread_id)
    cfg = _config(thread_id)
    if not _is_paused(thread_id):
        return await start_turn(thread_id, response)

    graph.update_state(
        cfg,
        {
            "current_query": response,
            "messages": [HumanMessage(content=response)],
            "clarity_status": None,
            "clarification_question": None,
        },
        as_node=_PAUSE_NODE,
    )
    result = await graph.ainvoke(None, config=cfg)
    return _format(thread_id, result)
