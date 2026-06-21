from functools import lru_cache
from typing import Type, TypeVar

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage
from pydantic import BaseModel

from app.config import settings


T = TypeVar("T", bound=BaseModel)


@lru_cache(maxsize=4)
def _build_llm(temperature: float) -> BaseChatModel:
    if settings.llm_provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        if not settings.anthropic_api_key:
            raise RuntimeError("ANTHROPIC_API_KEY is not set.")
        return ChatAnthropic(
            model=settings.anthropic_model,
            api_key=settings.anthropic_api_key,
            temperature=temperature,
            max_tokens=2048,
            timeout=60,
        )

    from langchain_openai import ChatOpenAI

    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not set.")
    kwargs: dict = {
        "model": settings.openai_model,
        "api_key": settings.openai_api_key,
        "temperature": temperature,
        "timeout": 60,
    }
    if settings.openai_base_url:
        kwargs["base_url"] = settings.openai_base_url
    return ChatOpenAI(**kwargs)


def get_llm(temperature: float = 0.2) -> BaseChatModel:
    return _build_llm(round(temperature, 2))


async def structured_call(
    messages: list[BaseMessage],
    schema: Type[T],
    temperature: float = 0.2,
) -> T:
    llm = get_llm(temperature=temperature)
    structured = llm.with_structured_output(schema)
    return await structured.ainvoke(messages)  # type: ignore[return-value]
