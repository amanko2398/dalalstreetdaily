from __future__ import annotations

import asyncio
import hashlib
from datetime import datetime
from pathlib import Path

import httpx
from loguru import logger
from pydantic import ValidationError
from tenacity import RetryError, retry, stop_after_attempt, wait_exponential

from dalalstreetdaily.config import SourceConfig
from dalalstreetdaily.models import SourceItem
from dalalstreetdaily.settings import Settings


def canonical_url(url: str) -> str:
    return url.split("#", 1)[0].rstrip("/")


def url_hash(url: str) -> str:
    return hashlib.sha256(canonical_url(url).encode("utf-8")).hexdigest()


class Fetcher:
    def __init__(self, settings: Settings, raw_dir: Path, concurrency: int = 6) -> None:
        self.settings = settings
        self.raw_dir = raw_dir
        self.concurrency = concurrency

    @retry(wait=wait_exponential(multiplier=1, min=1, max=10), stop=stop_after_attempt(3))
    async def _fetch_one(self, client: httpx.AsyncClient, source: SourceConfig) -> SourceItem:
        response = await client.get(str(source.url), follow_redirects=True, timeout=20)
        response.raise_for_status()
        html = response.text
        filename = f"{url_hash(str(response.url))}.html"
        path = self.raw_dir / filename
        path.write_text(html, encoding="utf-8")
        title = source.name
        text = html[:5000]
        return SourceItem(
            source_name=source.name,
            source_publication=source.name.split()[0],
            url=str(response.url),
            title=title,
            fetched_at=datetime.now(),
            raw_html_path=str(path),
            text=text,
        )

    async def fetch(self, sources: list[SourceConfig]) -> list[SourceItem]:
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        headers = {"User-Agent": self.settings.user_agent}
        limits = httpx.Limits(max_connections=self.concurrency)
        semaphore = asyncio.Semaphore(self.concurrency)
        async with httpx.AsyncClient(headers=headers, limits=limits) as client:

            async def guarded(source: SourceConfig) -> SourceItem | None:
                async with semaphore:
                    try:
                        return await self._fetch_one(client, source)
                    except RetryError as exc:
                        cause = exc.last_attempt.exception()
                        logger.warning(
                            "Fetch skipped for {}: {}",
                            source.name,
                            describe_fetch_error(cause),
                        )
                    except Exception as exc:
                        logger.warning(
                            "Fetch skipped for {}: {}",
                            source.name,
                            describe_fetch_error(exc),
                        )
                    return None

            results = await asyncio.gather(
                *(guarded(source) for source in sources if source.enabled)
            )
        return [item for item in results if item is not None]


def describe_fetch_error(exc: BaseException | None) -> str:
    if exc is None:
        return "unknown error"
    if isinstance(exc, httpx.HTTPStatusError):
        status = exc.response.status_code
        return f"HTTP {status} from {exc.request.url}"
    if isinstance(exc, httpx.RequestError):
        return f"request failed for {exc.request.url}: {exc.__class__.__name__}"
    if isinstance(exc, ValidationError):
        return "response could not be converted into a source item"
    return exc.__class__.__name__
