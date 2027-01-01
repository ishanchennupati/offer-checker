import re
from datetime import datetime, timezone
import httpx
from rules import FREE

def base(host: str) -> str:
    p = host.lower().strip(".").split(".")
    n = 3 if len(p) > 2 and p[-2] in {"co", "com", "org", "net", "ac", "gov"} else 2
    return ".".join(p[-n:])

def age_days(domain: str):
    """Days since registration, or None if it can't be looked up."""
    try:
        r = httpx.get(f"https://rdap.org/domain/{domain}", follow_redirects=True, timeout=6)
        r.raise_for_status()
        date = next(e["eventDate"] for e in r.json()["events"] if e["eventAction"] == "registration")
        return (datetime.now(timezone.utc) - datetime.fromisoformat(date.replace("Z", "+00:00"))).days
    except Exception:
        return None

def check_domains(text: str):
    mail = {base(d) for d in re.findall(r"@([\w-]+(?:\.[\w-]+)+)", text)} - FREE
    sites = {base(d) for d in re.findall(r"(?:https?://|\bwww\.)([\w-]+(?:\.[\w-]+)+)", text)}
    findings, notes = [], []
    if mail and sites and not mail & sites:
        findings.append({"id": "mismatch", "level": "care", "reason": "Email domain differs from the website", "evidence": f"{', '.join(mail)} / {', '.join(sites)}"})
    for d in sorted(mail | sites)[:4]:
        days = age_days(d)
        if days is None:
            notes.append(f"Couldn't check the age of {d}.")
        elif days < 365:
            findings.append({"id": "new_domain", "level": "high" if days < 90 else "care", "reason": "Website domain is very new", "evidence": f"{d}, registered {days} days ago"})
    return findings, notes
