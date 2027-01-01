import research

def test_mask():
    out = research.mask("Call 9876543210, mail ravi.k@acme.in, PAN ABCDE1234F")
    assert "9876543210" not in out and "ravi" not in out and "ABCDE1234F" not in out

def test_search_keeps_only_that_company(monkeypatch, tmp_path):
    monkeypatch.setattr(research, "CACHE", tmp_path / "c.json")
    rows = [{"url": "https://a.com/1", "title": "Acme Infotech review", "content": "charged a fee"},
            {"url": "https://b.com/2", "title": "Other Corp", "content": "scam"}]
    monkeypatch.setattr(research, "tavily", lambda q: rows)
    assert [s["url"] for s in research.search("Acme Infotech Pvt Ltd")] == ["https://a.com/1"]
