from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from app.agents.prompts import SYNTHESIS_SYSTEM
from app.graph.state import ResearchState
from app.services.llm import get_llm
from app.utils.logging import get_logger


logger = get_logger(__name__)

_HISTORY_TURNS = 8


def _conversation_history(state: ResearchState) -> str:
    msgs = (state.get("messages") or [])[-_HISTORY_TURNS:]
    if not msgs:
        return "(start of conversation)"
    lines = []
    for m in msgs:
        role = "User" if getattr(m, "type", "") == "human" else "Assistant"
        lines.append(f"{role}: {m.content}")
    return "\n".join(lines)


async def synthesis_agent(state: ResearchState) -> dict:
    user_prompt = (
        f"Conversation so far:\n{_conversation_history(state)}\n\n"
        f"Latest user question: \"{state['current_query']}\"\n"
        f"Company: {state.get('company_name')}\n"
        f"Findings: {state.get('research_findings')}\n"
        f"Sources: {state.get('sources')}\n\n"
        "Write the final answer for the user following the prescribed markdown format."
    )

    llm = get_llm(temperature=0.3)
    response = await llm.ainvoke([
        SystemMessage(content=SYNTHESIS_SYSTEM),
        HumanMessage(content=user_prompt),
    ])
    content = response.content if isinstance(response.content, str) else str(response.content)
    logger.info("Synthesis produced %d chars", len(content))

    return {
        "final_response": content,
        "messages": [AIMessage(content=content)],
    }
