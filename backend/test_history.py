import history

A, B = "a" * 32, "b" * 32
R = {"result": "High risk", "company": "Acme", "sources": [],
     "findings": [{"reason": "Asks you for money", "evidence": "SECRET words"}]}

def test_history(monkeypatch, tmp_path):
    monkeypatch.setattr(history, "DB", tmp_path / "h.db")
    history.save(A, R, [{"q": "Asked for money?", "a": "Yes", "said": "SECRET"}, {"q": "SECRET", "a": "Yes"}])
    item = history.listing(A)[0]
    assert "SECRET" not in str(item) and history.listing(B) == []
    history.delete(B, item["id"])
    assert len(history.listing(A)) == 1
    history.delete(A, item["id"])
    assert history.listing(A) == []

def test_old_checks_are_removed(monkeypatch, tmp_path):
    monkeypatch.setattr(history, "DB", tmp_path / "h.db")
    history.save(A, R, [])
    monkeypatch.setattr(history, "KEEP", -1)
    assert history.listing(A) == []
