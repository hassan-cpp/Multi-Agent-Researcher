from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from app.agents import clarity_agent, research_agent, synthesis_agent, validator_agent
from app.config import settings
from app.graph.state import ResearchState
from app.utils.logging import get_logger


logger = get_logger(__name__)


async def ask_user_node(state: ResearchState) -> dict:
    return {}


def route_after_clarity(state: ResearchState) -> str:
    return "ask_user" if state.get("clarity_status") == "needs_clarification" else "research"


def route_after_research(state: ResearchState) -> str:
    score = state.get("confidence_score") or 0.0
    return "synthesis" if score >= settings.confidence_threshold else "validator"


def route_after_validator(state: ResearchState) -> str:
    if (
        state.get("validation_result") == "insufficient"
        and state.get("retry_count", 0) < settings.max_research_retries
    ):
        return "research"
    return "synthesis"


def build_graph():
    builder = StateGraph(ResearchState)

    builder.add_node("clarity", clarity_agent)
    builder.add_node("ask_user", ask_user_node)
    builder.add_node("research", research_agent)
    builder.add_node("validator", validator_agent)
    builder.add_node("synthesis", synthesis_agent)

    builder.add_edge(START, "clarity")
    builder.add_conditional_edges(
        "clarity",
        route_after_clarity,
        {"ask_user": "ask_user", "research": "research"},
    )
    builder.add_edge("ask_user", "clarity")
    builder.add_conditional_edges(
        "research",
        route_after_research,
        {"synthesis": "synthesis", "validator": "validator"},
    )
    builder.add_conditional_edges(
        "validator",
        route_after_validator,
        {"research": "research", "synthesis": "synthesis"},
    )
    builder.add_edge("synthesis", END)

    return builder.compile(
        checkpointer=MemorySaver(),
        interrupt_before=["ask_user"],
    )


graph = build_graph()
