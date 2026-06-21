from langchain_core.messages import HumanMessage, SystemMessage

from app.agents.prompts import VALIDATOR_SYSTEM
from app.graph.state import ResearchState
from app.models.schemas import ValidatorOutput
from app.services.llm import structured_call
from app.utils.logging import get_logger


logger = get_logger(__name__)


async def validator_agent(state: ResearchState) -> dict:
    user_prompt = (
        f"User question: {state['current_query']}\n"
        f"Company: {state.get('company_name')}\n"
        f"Confidence score from research: {state.get('confidence_score')}\n"
        f"Findings: {state.get('research_findings')}\n"
        f"Source count: {len(state.get('sources') or [])}\n"
        f"Attempt: {state.get('retry_count', 0)}\n\n"
        "Decide validation_result and list any missing_areas (empty if sufficient)."
    )

    result = await structured_call(
        [SystemMessage(content=VALIDATOR_SYSTEM), HumanMessage(content=user_prompt)],
        ValidatorOutput,
    )
    logger.info(
        "Validator: %s missing=%s", result.validation_result, result.missing_areas
    )

    return {
        "validation_result": result.validation_result,
        "missing_areas": result.missing_areas,
    }
