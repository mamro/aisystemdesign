"""Fetch several web pages at once and report what happened to each one."""

import asyncio
import sys
import time
from dataclasses import dataclass

import httpx

PAGES = [
    "https://example.com",
    "https://www.python.org",
    "https://this-site-does-not-exist.invalid",
]


@dataclass
class PageResult:
    url: str
    seconds: float
    status: int | None = None
    size: int = 0
    error: str | None = None


async def fetch(client: httpx.AsyncClient, url: str) -> PageResult:
    start = time.perf_counter()
    try:
        response = await client.get(url)
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        seconds = time.perf_counter() - start
        return PageResult(url, seconds, status=exc.response.status_code, error="bad status")
    except httpx.RequestError as exc:
        seconds = time.perf_counter() - start
        return PageResult(url, seconds, error=type(exc).__name__)
    seconds = time.perf_counter() - start
    return PageResult(url, seconds, response.status_code, len(response.content))


async def fetch_all(urls: list[str]) -> list[PageResult]:
    async with httpx.AsyncClient(timeout=5.0, follow_redirects=True) as client:
        return await asyncio.gather(*(fetch(client, url) for url in urls))


def main() -> int:
    start = time.perf_counter()
    results = asyncio.run(fetch_all(PAGES))
    total = time.perf_counter() - start

    for r in results:
        outcome = f"failed: {r.error}" if r.error else f"{r.status}, {r.size} bytes"
        print(f"{r.seconds:5.2f} s  {r.url}  {outcome}")

    waited = sum(r.seconds for r in results)
    print(f"Total {total:.2f} s. One after another it would be about {waited:.2f} s.")
    return 1 if any(r.error for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())