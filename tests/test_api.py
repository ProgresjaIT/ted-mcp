import json
from io import BytesIO
from unittest.mock import patch

import pytest

from ted_mcp.api import TedAPIError, TedClient


def test_search_body_and_multilingual_raw(monkeypatch):
    payload = {"notices": [{"notice-title": {"deu": ["Titel"], "eng": ["Title"]}}], "totalNoticeCount": 1}
    class Response:
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def read(self): return json.dumps(payload).encode()
    def fake_open(req, timeout):
        body = json.loads(req.data)
        assert body["paginationMode"] == "ITERATION"
        assert body["iterationNextToken"] == "next"
        return Response()
    monkeypatch.setattr("ted_mcp.api.urlopen", fake_open)
    out = TedClient().search("buyer-country=DEU", ["notice-title"], pagination_mode="ITERATION",
                             iteration_next_token="next")
    assert out["notices"][0]["notice-title"]["text"] == ["Title"]
    assert out["raw"] == payload


@pytest.mark.parametrize("kwargs", [{"limit": 251}, {"page": 0}, {"pagination_mode": "BAD"}, {"query": ""}])
def test_invalid_arguments(kwargs):
    with pytest.raises(ValueError):
        TedClient().search(**{"query": "x", **kwargs})


def test_api_errors_are_reported(monkeypatch):
    from urllib.error import HTTPError
    error = HTTPError("https://api.ted.europa.eu", 400, "bad", {}, BytesIO(b"invalid query"))
    monkeypatch.setattr("ted_mcp.api.urlopen", lambda *a, **k: (_ for _ in ()).throw(error))
    with pytest.raises(TedAPIError, match="HTTP 400"):
        TedClient(retries=0).search("bad")
