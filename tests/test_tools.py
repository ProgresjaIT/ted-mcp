from ted_mcp import server


def test_tool_queries(monkeypatch):
    seen = []
    monkeypatch.setattr(server, "client", type("C", (), {"search": lambda self, *a, **k: seen.append((a, k)) or {}})())
    server.get_notice("123-2026")
    assert 'publication-number="123-2026"' in seen[-1][0][0]
    server.search_active_tenders("buyer-country=DEU")
    assert seen[-1][0][6] == "ACTIVE"
    server.search_awards("buyer-country=DEU")
    assert "notice-type=can-standard" in seen[-1][0][0]
