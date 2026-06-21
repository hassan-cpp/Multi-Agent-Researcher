from langchain_core.messages import HumanMessage, SystemMessage

from app.agents.prompts import CLARITY_SYSTEM
from app.graph.state import ResearchState
from app.models.schemas import ClarityOutput
from app.services.llm import structured_call
from app.utils.logging import get_logger


logger = get_logger(__name__)

_HISTORY_TURNS = 6


def _format_history(state: ResearchState) -> str:
    msgs = state.get("messages") or []
    recent = msgs[-(_HISTORY_TURNS + 1):-1] if len(msgs) > 1 else []
    if not recent:
        return "(no prior turns)"
    lines = []
    for m in recent:
        role = "user" if getattr(m, "type", "") == "human" else "assistant"
        lines.append(f"{role}: {m.content}")
    return "\n".join(lines)


async def clarity_agent(state: ResearchState) -> dict:
    query = state["current_query"]
    prior_company = state.get("company_name")
    history = _format_history(state)

    user_prompt = (
        f"Conversation so far:\n{history}\n\n"
        f'Latest user message: "{query}"\n'
        f"Previously discussed company (if any): {prior_company or 'none'}\n\n"
        "Decide clarity_status. If clear, set company_name (resolving pronouns from context). "
        "If unclear, write a single short clarification_question."
    )

    result = await structured_call(
        [SystemMessage(content=CLARITY_SYSTEM), HumanMessage(content=user_prompt)],
        ClarityOutput,
    )
    logger.info(
        "Clarity: status=%s company=%s", result.clarity_status, result.company_name
    )

    return {
        "clarity_status": result.clarity_status,
        "clarification_question": result.clarification_question,
        "company_name": result.company_name or prior_company,
    }
