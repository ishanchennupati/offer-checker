MEANING = {
    "fee": "It asks you for money. A genuine employer doesn't charge you to give you work, whatever the amount or whatever the fee is called.",
    "otp": "It asks for an OTP, PIN or password. No employer needs these.",
    "app": "It asks you to install an app, which can give a stranger control of your phone.",
    "deadline": "It rushes you, which leaves you less time to check.",
    "no_interview": "It offers the role without interviewing you.",
    "documents": "It wants ID or bank details before you've confirmed who is asking.",
    "not_applied": "You never applied for it.",
    "free_email": "It uses a free email address instead of a company one.",
    "mismatch": "The email address and the website don't match.",
    "new_domain": "Its website was set up only recently.",
}
OPENING = {"Likely scam": "This looks like a scam. Don't go ahead with it.",
           "High risk": "Treat this as a scam unless the company proves otherwise.",
           "Be careful": "Something here needs checking before you go any further.",
           "Couldn't verify": "I couldn't confirm who is behind this, so don't rely on it yet.",
           "No complaints found": "I found no warning signs or matched complaints, but that doesn't prove it's genuine."}

def summarise(result, findings, complaints):
    ordered = sorted(findings, key=lambda f: f["level"] != "high")
    lines = [OPENING[result]] + [MEANING[f["id"]] for f in ordered[:3] if f.get("id") in MEANING]
    if complaints:
        lines.append("People online have also reported problems with this company name. Check the sources.")
    return " ".join(lines)

def decide(findings: list, sources: list, company: str | None):
    """Fixed rules. The AI only labels pages; it never picks the verdict."""
    complaints = len({s["quote"].lower() for s in sources if s["kind"] == "complaint"})
    judged = sum(s["kind"] != "unchecked" for s in sources)
    high = any(f["level"] == "high" for f in findings)
    if high or complaints >= 3:
        result = "Likely scam"
    elif complaints == 2 or len(findings) >= 3:
        result = "High risk"
    elif findings or complaints:
        result = "Be careful"
    elif not company or judged < 2:
        result = "Couldn't verify"
    else:
        result = "No complaints found"

    why = [f'The offer: {f["reason"].lower()} ("{f["evidence"]}").' if f["evidence"] else f'From your answer: {f["reason"].lower()}.' for f in findings] or ["I saw no warning signs in the offer itself."]
    if not company:
        why.append("I don't know the company, so I did not search.")
    else:
        why.append(f"Online: {complaints} separate complaint(s) about {company} with a quote I could match to the page.")
        if any(s["kind"] == "impersonation" for s in sources):
            why.append("Some pages say others pretend to be this company. Confirm through its official site.")
    why.append("Complaints are what people reported, not proven facts. This result never proves an offer is genuine.")
    return result, why
