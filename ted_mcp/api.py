"""Small, validated client for the official TED API v3 Search API."""
from __future__ import annotations

import json
import os
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ENDPOINT = "https://api.ted.europa.eu/v3/notices/search"
MAX_LIMIT = 250
PAGINATION = {"PAGE_NUMBER", "ITERATION"}


class TedAPIError(RuntimeError):
    """TED returned an HTTP error, invalid response, or transport failure."""


def normalize(value: Any, language: str = "eng") -> Any:
    """Add a preferred-language view without discarding translations or data."""
    if isinstance(value, dict):
        if language in value and value and all(
            isinstance(v, (str, list)) for v in value.values()
        ):
            selected = value.get(language) or next(iter(value.values()))
            return {"text": normalize(selected, language), "translations": value}
        return {k: normalize(v, language) for k, v in value.items()}
    if isinstance(value, list):
        return [normalize(v, language) for v in value]
    return value


class TedClient:
    def __init__(self, timeout: float = 30, retries: int = 2, endpoint: str = ENDPOINT):
        if timeout <= 0 or retries < 0:
            raise ValueError("timeout must be positive and retries must be non-negative")
        self.timeout, self.retries, self.endpoint = timeout, retries, endpoint

    def search(self, query: str, fields: list[str] | None = None, limit: int = 20,
               page: int = 1, pagination_mode: str = "PAGE_NUMBER",
               iteration_next_token: str | None = None, scope: str = "ALL",
               language: str = "eng", raw: bool = False) -> dict[str, Any]:
        if not isinstance(query, str) or not query.strip():
            raise ValueError("query must be a non-empty TED expert-search expression")
        if not 1 <= limit <= MAX_LIMIT:
            raise ValueError(f"limit must be between 1 and {MAX_LIMIT}")
        if not isinstance(page, int) or page < 1:
            raise ValueError("page must be a positive integer")
        if pagination_mode not in PAGINATION:
            raise ValueError("pagination_mode must be PAGE_NUMBER or ITERATION")
        if pagination_mode == "ITERATION" and iteration_next_token and not isinstance(iteration_next_token, str):
            raise ValueError("iteration_next_token must be a string")
        if not isinstance(language, str) or len(language) != 3:
            raise ValueError("language must be a three-letter language code")
        if fields is not None and (not isinstance(fields, list) or any(not isinstance(f, str) or not f for f in fields)):
            raise ValueError("fields must be a list of non-empty TED field names")
        body: dict[str, Any] = {"query": query.strip(), "fields": fields or ["publication-number", "notice-title", "publication-date", "buyer-name", "buyer-country"], "limit": limit, "scope": scope, "paginationMode": pagination_mode}
        if pagination_mode == "PAGE_NUMBER":
            body["page"] = page
        elif iteration_next_token:
            body["iterationNextToken"] = iteration_next_token
        if len(body["fields"]) * limit > 10000:
            raise ValueError("fields × limit exceeds TED's 10,000-fields-per-page limit")

        encoded = json.dumps(body).encode()
        for attempt in range(self.retries + 1):
            try:
                req = Request(self.endpoint, data=encoded, headers={"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "ted-mcp/0.1"}, method="POST")
                with urlopen(req, timeout=self.timeout) as response:
                    result = json.loads(response.read())
                if not isinstance(result, dict) or not isinstance(result.get("notices", []), list):
                    raise TedAPIError("TED returned an unexpected response shape")
                if raw:
                    return result
                return {**result, "notices": [normalize(n, language) for n in result.get("notices", [])], "raw": result}
            except HTTPError as exc:
                detail = exc.read().decode("utf-8", "replace")[:2000]
                if exc.code not in (429, 500, 502, 503, 504) or attempt >= self.retries:
                    raise TedAPIError(f"TED API HTTP {exc.code}: {detail}") from exc
                try:
                    delay = min(float(exc.headers.get("Retry-After", 0)), 10)
                except ValueError:
                    delay = 0
                time.sleep(delay or 0.5 * (2 ** attempt))
            except (URLError, TimeoutError, json.JSONDecodeError) as exc:
                if attempt >= self.retries:
                    raise TedAPIError(f"TED API request failed: {exc}") from exc
                time.sleep(0.5 * (2 ** attempt))
        raise TedAPIError("TED API retries exhausted")


client = TedClient(timeout=float(os.getenv("TED_TIMEOUT", "30")), retries=int(os.getenv("TED_RETRIES", "2")))
