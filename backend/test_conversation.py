import conversation as c

def test_flow_without_ai_for_taps(monkeypatch):
    monkeypatch.setattr(c, "extract", lambda m, a: {"company": "Prodigy", "fee": True})
    r = c.turn({}, "Prodigy wants a certificate fee from me")
    assert r["case"]["asked"] == "confirm" and "Don't pay" in r["reply"]
    monkeypatch.setattr(c, "extract", lambda m, a: 1 / 0)  # taps must not call the AI
    r = c.turn(r["case"], tap="yes")
    r = c.turn(r["case"], tap="no")
    assert r["answers"] == ["fee", "not_applied"] and r["case"]["asked"] == "interview"

def test_works_when_ai_fails(monkeypatch):
    monkeypatch.setattr(c, "extract", lambda m, a: 1 / 0)
    r = c.turn({}, "Pay Rs. 999 certificate fee")
    assert r["answers"] == ["fee"] and r["case"]["asked"] == "company"
    r = c.turn(r["case"], "Prodigy InfoTech")
    assert r["case"]["company"] == "Prodigy InfoTech"

def test_answers_are_recorded(monkeypatch):
    monkeypatch.setattr(c, "extract", lambda m, a: {})
    r = c.turn({}, "Please reply in 24 hours")
    r = c.turn(r["case"], "Acme Labs")
    r = c.turn(r["case"], tap="no")
    rows = {x["q"]: (x["a"], x["said"]) for x in r["summary"]}
    assert rows["Pushing you to hurry?"] == ("Yes", "reply in 24 hours")
    assert rows["Did you apply yourself?"] == ("No", "")
    r = c.turn(r["case"], "nobody asked me to pay any fee")
    assert not r["case"]["facts"].get("fee")
