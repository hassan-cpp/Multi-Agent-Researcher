from langchain_core.messages import HumanMessage, SystemMessage

from app.agents.prompts import RESEARCH_SYSTEM
from app.graph.state import ResearchState
from app.models.schemas import ResearchOutput
from app.services.llm import structured_call
from app.services.search import SearchBundle, search_service
from app.utils.logging import get_logger


logger = get_logger(__name__)


def _build_query(state: ResearchState) -> str:
    company = (state.get("company_name") or "").strip()
    user_q = state["current_query"].strip()
    missing = state.get("missing_areas") or []
    parts = [company] if company else []
    if missing:
        parts.append(" ".join(missing))
    else:
        parts.append(user_q)
    return " ".join(p for p in parts if p) or user_q


def _format_results(bundle: SearchBundle) -> str:
    lines: list[str] = []
    if bundle.answer:
        lines.append(f"Tavily summary: {bundle.answer}")
    for i, r in enumerate(bundle.results, 1):
        lines.append(f"[{i}] {r.title} — {r.url}\n{r.content}")
    return "\n\n".join(lines) if lines else "(no results)"


async def research_agent(state: ResearchState) -> dict:
    query = _build_query(state)
    bundle = await search_service.search(query)

    user_prompt = (
        f"User question: {state['current_query']}\n"
        f"Company: {state.get('company_name') or '(unknown)'}\n"
        f"Missing areas to focus on (from validator, if any): "
        f"{state.get('missing_areas') or 'none'}\n\n"
        f"Search results:\n{_format_results(bundle)}\n\n"
        "Produce structured findings, a confidence_score (0-10), and the sources you used."
    )

    result = await structured_call(
        [SystemMessage(content=RESEARCH_SYSTEM), HumanMessage(content=user_prompt)],
        ResearchOutput,
    )

    sources = result.sources or bundle.urls

    retry_count = state.get("retry_count", 0) + 1
    logger.info(
        "Research: confidence=%.1f attempt=%d sources=%d",
        result.confidence_score, retry_count, len(sources),
    )

    return {
        "research_findings": result.findings.model_dump(),
        "confidence_score": result.confidence_score,
        "sources": sources,
        "retry_count": retry_count,
    }
