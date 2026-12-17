"""Opt-in integration test: TED_LIVE_TEST=1 pytest tests/test_live.py"""
import os

import pytest

from ted_mcp.api import TedClient

pytestmark = pytest.mark.skipif(os.getenv("TED_LIVE_TEST") != "1", reason="set TED_LIVE_TEST=1 to call live TED API")


def test_live_ted_search():
    response = TedClient(timeout=20, retries=1).search(
        "publication-date>=today(-7)", ["publication-number", "publication-date", "notice-title"], limit=1, raw=True
    )
    assert isinstance(response["notices"], list)
    assert "totalNoticeCount" in response
