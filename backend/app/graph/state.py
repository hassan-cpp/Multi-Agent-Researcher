from typing import Annotated, Literal, Optional, TypedDict

from langgraph.graph.message import add_messages


class ResearchState(TypedDict, total=False):
    messages: Annotated[list, add_messages]

    current_query: str
    company_name: Optional[str]

    clarity_status: Optional[Literal["clear", "needs_clarification"]]
    clarification_question: Optional[str]

    research_findings: Optional[dict]
    confidence_score: Optional[float]
    sources: list[str]

    validation_result: Optional[Literal["sufficient", "insufficient"]]
    missing_areas: list[str]
    retry_count: int

    final_response: Optional[str]
