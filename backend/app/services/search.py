from __future__ import annotations

import asyncio
from dataclasses import dataclass

from tavily import TavilyClient
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings
from app.utils.logging import get_logger


logger = get_logger(__name__)


@dataclass
class SearchResult:
    title: str
    url: str
    content: str
    score: float

    def to_dict(self) -> dict:
        return {"title": self.title, "url": self.url, "content": self.content, "score": self.score}


@dataclass
class SearchBundle:
    answer: str
    results: list[SearchResult]

    @property
    def urls(self) -> list[str]:
        return [r.url for r in self.results if r.url]

    def to_dict(self) -> dict:
        return {"answer": self.answer, "results": [r.to_dict() for r in self.results]}


class SearchService:
    def __init__(self) -> None:
        self._client: TavilyClient | None = None

    def _client_or_raise(self) -> TavilyClient:
        if not settings.tavily_api_key:
            raise RuntimeError("TAVILY_API_KEY is not set.")
        if self._client is None:
            self._client = TavilyClient(api_key=settings.tavily_api_key)
        return self._client

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8), reraise=True)
    def _search_sync(self, query: str, max_results: int) -> dict:
        return self._client_or_raise().search(
            query=query,
            search_depth="advanced",
            max_results=max_results,
            include_answer=True,
        )

    async def search(self, query: str, max_results: int = 6) -> SearchBundle:
        clean_query = query.strip()[:380]
        logger.info("Tavily search: %s", clean_query)
        raw = await asyncio.to_thread(self._search_sync, clean_query, max_results)
        results = [
            SearchResult(
                title=(r.get("title") or "").strip()[:200],
                url=(r.get("url") or "").strip(),
                content=(r.get("content") or "").strip()[:1500],
                score=float(r.get("score") or 0.0),
            )
            for r in raw.get("results", [])
        ]
        return SearchBundle(answer=(raw.get("answer") or "").strip(), results=results)


search_service = SearchService()
