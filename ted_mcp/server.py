"""MCP entry point exposing the documented TED Search API operation."""
from __future__ import annotations

import os
from typing import Any

from mcp.server import MCPServer

from .api import TedClient, client

mcp = MCPServer("ted-mcp", log_level="WARNING")


def _search(query: str, fields: list[str] | None = None, limit: int = 20,
            page: int = 1, pagination_mode: str = "PAGE_NUMBER",
            iteration_next_token: str | None = None, scope: str = "ALL",
            language: str = "eng", raw: bool = False) -> dict[str, Any]:
    return client.search(query, fields, limit, page, pagination_mode,
                         iteration_next_token, scope, language, raw)


@mcp.tool()
def search_notices(query: str, fields: list[str] | None = None, limit: int = 20,
                   page: int = 1, pagination_mode: str = "PAGE_NUMBER",
                   iteration_next_token: str | None = None, scope: str = "ALL",
                   language: str = "eng", raw: bool = False) -> dict[str, Any]:
    """Search TED notices using its expert-query syntax."""
    return _search(query, fields, limit, page, pagination_mode, iteration_next_token, scope, language, raw)


@mcp.tool()
def get_notice(publication_number: str, language: str = "eng", raw: bool = False) -> dict[str, Any]:
    """Retrieve a published notice by TED publication number."""
    if not publication_number.strip():
        raise ValueError("publication_number is required")
    return _search(f'publication-number="{publication_number.strip()}"', language=language, raw=raw)


@mcp.tool()
def search_active_tenders(query: str, fields: list[str] | None = None, limit: int = 20,
                          page: int = 1, pagination_mode: str = "PAGE_NUMBER",
                          iteration_next_token: str | None = None,
                          language: str = "eng", raw: bool = False) -> dict[str, Any]:
    """Search currently active TED tenders, optionally with an expert query filter."""
    return _search(query, fields, limit, page, pagination_mode,
                   iteration_next_token, "ACTIVE", language, raw)


@mcp.tool()
def search_awards(query: str = "", fields: list[str] | None = None, limit: int = 20,
                  page: int = 1, pagination_mode: str = "PAGE_NUMBER",
                  iteration_next_token: str | None = None, language: str = "eng",
                  raw: bool = False) -> dict[str, Any]:
    """Search contract award notices (TED notice-type can-standard) with extra filters."""
    expression = "notice-type=can-standard"
    if query.strip():
        expression += f" AND ({query.strip()})"
    return _search(expression, fields, limit, page, pagination_mode, iteration_next_token, "ALL", language, raw)


@mcp.tool()
def get_documents(publication_number: str, language: str = "eng") -> dict[str, Any]:
    """Return TED's document rendition URLs (HTML, PDF, XML) for a notice."""
    result = get_notice(publication_number, language, raw=True)
    notices = result.get("notices", [])
    return {"publication_number": publication_number, "documents": notices[0].get("links") if notices else None,
            "raw": result}


@mcp.tool()
def search_buyer(buyer: str, country: str | None = None, fields: list[str] | None = None,
                 limit: int = 20, page: int = 1, pagination_mode: str = "PAGE_NUMBER",
                 iteration_next_token: str | None = None, language: str = "eng",
                 raw: bool = False) -> dict[str, Any]:
    """Search notices by TED buyer-name and optionally buyer-country."""
    if not buyer.strip():
        raise ValueError("buyer is required")
    query = f'buyer-name~"{buyer.strip().replace(chr(34), chr(92) + chr(34))}"'
    if country:
        query += f" AND buyer-country={country.strip().upper()}"
    return _search(query, fields, limit, page, pagination_mode, iteration_next_token, "ALL", language, raw)


@mcp.tool()
def search_supplier(supplier: str, country: str | None = None, fields: list[str] | None = None,
                    limit: int = 20, page: int = 1, pagination_mode: str = "PAGE_NUMBER",
                    iteration_next_token: str | None = None, language: str = "eng",
                    raw: bool = False) -> dict[str, Any]:
    """Search notices by TED winner-name and optionally winner-country."""
    if not supplier.strip():
        raise ValueError("supplier is required")
    query = f'winner-name~"{supplier.strip().replace(chr(34), chr(92) + chr(34))}"'
    if country:
        query += f" AND winner-country={country.strip().upper()}"
    return _search(query, fields, limit, page, pagination_mode, iteration_next_token, "ALL", language, raw)


@mcp.tool()
def expert_search(query: str, fields: list[str] | None = None, limit: int = 20,
                   page: int = 1, pagination_mode: str = "PAGE_NUMBER",
                   iteration_next_token: str | None = None, scope: str = "ALL",
                   language: str = "eng", raw: bool = False) -> dict[str, Any]:
    """Run an arbitrary TED expert-search expression."""
    return _search(query, fields, limit, page, pagination_mode, iteration_next_token, scope, language, raw)


def main() -> None:
    transport = os.getenv("MCP_TRANSPORT", "stdio").lower()
    if transport == "stdio":
        mcp.run()
    elif transport in {"streamable-http", "http"}:
        mcp.run(transport="streamable-http", host=os.getenv("MCP_HOST", "0.0.0.0"),
                port=int(os.getenv("MCP_PORT", "8000")))
    else:
        raise ValueError("MCP_TRANSPORT must be stdio or streamable-http")


if __name__ == "__main__":
    main()
