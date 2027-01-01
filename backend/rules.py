import re

FREE = {"gmail.com", "yahoo.com", "yahoo.co.in", "outlook.com", "hotmail.com", "rediffmail.com", "proton.me", "protonmail.com"}

# (id, level, reason, pattern)
RULES = [
    ("fee", "high", "Asks you for money",
     r"\b(pay|deposit|transfer|send)\b[^.!?\n]{0,60}(₹|\brs\.?|\binr\b|\bfees?\b|\bdeposit\b|\bamount\b)|\bask(s|ed|ing)?\b[^.!?\n]{0,30}\b(money|amount|fees?|payment)\b|\b(registration|processing|training|security|verification)\s+(fee|charge|deposit)"),
    ("otp", "high", "Asks for an OTP, PIN or password",
     r"\b(share|send|tell|enter|provide|give)\b[^.!?\n]{0,40}\b(otp|pin|password|cvv)\b"),
    ("app", "high", "Asks you to install an app or APK",
     r"\b(install|download)\b[^.!?\n]{0,40}(\bapk\b|anydesk|teamviewer|quicksupport)"),
    ("deadline", "care", "Pushes you to act very fast",
     r"\b(reply|respond|pay|confirm|join)\b[^.!?\n]{0,30}\bin\s+\d+\s*(hours?|hrs?)\b|\bwithin\s+\d+\s*(hours?|hrs?|minutes?)\b|\b(today only|immediately|urgent(ly)?|last chance)\b"),
    ("no_interview", "care", "Offers a job without an interview",
     r"\b(no interview|without (an )?interview|direct (selection|joining))\b"),
    ("documents", "care", "Asks for identity or bank documents",
     r"\b(send|share|upload|submit)\b[^.!?\n]{0,60}\b(aadhaar|aadhar|pan card|passbook|bank details)\b"),
]
NEGATION = re.compile(r"\b(never|not|no need|no one|nobody|don't|do not|didn't|haven't|hasn't|won't|will not)\b[^.!?\n,;]{0,30}$", re.I)

def sentence(text, start):
    """From the match to the end of its sentence ("Rs. 2000" is not an end)."""
    rest = text[start:start + 120]
    end = re.search(r"(?<!\bRs)(?<!\brs)[.!?](\s|$)|\n", rest)
    return rest[:end.start()] if end else rest

def verdict(findings, notes=()):
    findings.sort(key=lambda f: f["level"] != "high")
    if any(f["level"] == "high" for f in findings) or len(findings) >= 3:
        result = "High risk"
    else:
        result = "Be careful" if findings else "No warning signs in the wording"
    return {"result": result, "findings": findings, "notes": list(notes)}

CALL = {"fee": ("high", "Asked you to pay"), "otp": ("high", "Asked for an OTP or PIN"),
        "app": ("high", "Asked you to install an app"), "deadline": ("care", "Asked you to decide today"),
        "not_applied": ("care", "You did not apply for this role"),
        "documents": ("care", "Asked for Aadhaar, PAN or bank details"), "no_interview": ("care", "Offered a job with no interview")}

def check_call(answers):
    return verdict([{"id": a, "level": CALL[a][0], "reason": CALL[a][1], "evidence": ""} for a in dict.fromkeys(answers) if a in CALL])

def check(text: str) -> dict:
    findings = []
    for rule_id, level, reason, pattern in RULES:
        for m in re.finditer(pattern, text, re.I):
            if NEGATION.search(text[:m.start()]):
                continue  # e.g. "we never ask you to pay a fee"
            findings.append({"id": rule_id, "level": level, "reason": reason, "evidence": sentence(text, m.start())})
            break
    for m in re.finditer(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)", text):
        if m.group(1).lower() in FREE:
            findings.append({"id": "free_email", "level": "care", "reason": "Uses a free email address, not a company one", "evidence": m.group(0)})
            break
    return verdict(findings)
