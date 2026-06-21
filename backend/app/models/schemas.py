from typing import Literal, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    thread_id: str = Field(..., min_length=1, description="Conversation identifier")
    message: str = Field(..., min_length=1)


class ResumeRequest(BaseModel):
    thread_id: str = Field(..., min_length=1)
    response: str = Field(..., min_length=1, description="User reply to a clarification")


class ChatResponse(BaseModel):
    thread_id: str
    type: Literal["message", "clarification"]
    content: str
    sources: list[str] = Field(default_factory=list)


class ClarityOutput(BaseModel):
    clarity_status: Literal["clear", "needs_clarification"]
    clarification_question: Optional[str] = Field(
        default=None, description="Required when clarity_status == 'needs_clarification'."
    )
    company_name: Optional[str] = Field(
        default=None, description="The company the user wants researched (resolved from context)."
    )


class ResearchFindings(BaseModel):
    overview: Optional[str] = None
    recent_developments: list[str] = Field(default_factory=list)
    leadership: list[str] = Field(default_factory=list)
    financials: list[str] = Field(default_factory=list)
    competitors: list[str] = Field(default_factory=list)


class ResearchOutput(BaseModel):
    findings: ResearchFindings
    confidence_score: float = Field(ge=0.0, le=10.0)
    sources: list[str] = Field(default_factory=list)


class ValidatorOutput(BaseModel):
    validation_result: Literal["sufficient", "insufficient"]
    missing_areas: list[str] = Field(default_factory=list)
