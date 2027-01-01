from rules import check

def test_fee_is_high_risk():
    assert check("Pay Rs. 1500 registration fee to confirm")["result"] == "High risk"

def test_disclaimer_is_not_flagged():
    assert check("We never ask you to pay any fee. Do not share your OTP.")["findings"] == []

def test_free_email():
    assert check("Write to hr.acme@gmail.com")["result"] == "Be careful"

def test_evidence_keeps_amount():
    r = check("Pay Rs. 2000 registration fee today. Bye")
    assert r["findings"][0]["evidence"] == "Pay Rs. 2000 registration fee today"

def test_new_domain(monkeypatch):
    import domains
    monkeypatch.setattr(domains, "age_days", lambda d: 20)
    findings, _ = domains.check_domains("hr@acme-careers.in see www.acme.com")
    assert [f["id"] for f in findings] == ["mismatch", "new_domain", "new_domain"]
