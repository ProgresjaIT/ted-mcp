from ted_mcp import server


def test_tool_queries(monkeypatch):
    seen = []
    monkeypatch.setattr(server, "client", type("C", (), {"search": lambda self, *a, **k: seen.append((a, k)) or {}})())
    server.get_notice("123-2026")
    assert 'publication-number="123-2026"' in seen[-1][0][0]
    server.search_active_tenders("buyer-country=DEU")
    assert seen[-1][0][6] == "ACTIVE"
    assert seen[-1][0][0] == "form-type=competition AND (buyer-country=DEU) SORT BY publication-date DESC"
    server.search_awards()
    assert seen[-1][0][0] == "form-type=result SORT BY publication-date DESC"
    server.search_awards("buyer-country=DEU OR buyer-country=POL SORT BY publication-date DESC")
    assert seen[-1][0][0] == "form-type=result AND (buyer-country=DEU OR buyer-country=POL) SORT BY publication-date DESC"
    server.search_awards("SORT BY publication-date ASC")
    assert seen[-1][0][0] == "form-type=result SORT BY publication-date ASC"
    server.search_awards('buyer-name~"sort by size"')
    assert seen[-1][0][0] == 'form-type=result AND (buyer-name~"sort by size") SORT BY publication-date DESC'
