import research
from decide import decide

S = lambda kind, q: {"kind": kind, "quote": q}
HIGH = [{"level": "high", "reason": "Asks you for money", "evidence": "pay", "id": "fee"}]

def test_verdicts():
    assert decide(HIGH, [S("complaint", "charged me")], "Acme")[0] == "Likely scam"
    assert decide([], [S("complaint", "a fee"), S("complaint", "no reply")], "Acme")[0] == "High risk"
    assert decide([], [], "Acme")[0] == "Couldn't verify"
    assert decide([], [S("impersonation", "x"), S("official", "y")], "Acme")[0] == "No complaints found"

def test_invented_quote_is_not_counted(monkeypatch):
    monkeypatch.setattr(research, "gemini", lambda p: [{"i": 0, "kind": "complaint", "quote": "they stole my money"}])
    out = research.judge("Acme", [{"url": "u", "content": "Acme gave me a certificate"}])
    assert out[0]["kind"] == "unchecked"

def test_check_endpoint(monkeypatch):
    import main
    monkeypatch.setattr(main, "company_name", lambda t: None)
    r = main.run_check(main.Case(text="Pay Rs. 500 fee", answers=["fee", "not_applied"]))
    assert r["result"] == "Likely scam" and "whatever the amount" in r["summary"] and [f["id"] for f in r["findings"]] == ["fee", "not_applied"]

def test_vague_money_request_counts():
    from rules import check
    assert check("they asked me for some amount")["findings"][0]["id"] == "fee"
    assert check("they never asked for money")["findings"] == []
