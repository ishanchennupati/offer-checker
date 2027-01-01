"""Saved results only. Never the student's messages, files or quoted words."""
import json, re, sqlite3, time
from pathlib import Path
from conversation import SHORT

DB = Path(__file__).with_name("history.db")
KEEP = 90 * 86400

def run(sql: str, args=()):
    db = sqlite3.connect(DB)
    try:
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS checks (id INTEGER PRIMARY KEY, owner TEXT, at REAL, data TEXT)")
            db.execute("DELETE FROM checks WHERE at < ?", (time.time() - KEEP,))
            return db.execute(sql, args).fetchall()
    finally:
        db.close()

def valid(owner: str) -> bool:
    return bool(re.fullmatch(r"[0-9a-f]{32}", owner))

def save(owner: str, result: dict, rows: list):
    data = {"result": result["result"], "summary": result.get("summary", ""), "company": result["company"],
            "reasons": [f["reason"] for f in result["findings"]],
            "sources": [{k: s[k] for k in ("url", "title", "site", "kind")} for s in result["sources"]],
            "answers": [{"q": r["q"], "a": r["a"]} for r in rows
                        if r.get("q") in SHORT.values() and r.get("a") in ("Yes", "No", "Not sure")]}
    run("INSERT INTO checks (owner, at, data) VALUES (?, ?, ?)", (owner, time.time(), json.dumps(data)))

def listing(owner: str):
    rows = run("SELECT id, at, data FROM checks WHERE owner = ? ORDER BY at DESC LIMIT 50", (owner,))
    return [{"id": i, "at": at, **json.loads(d)} for i, at, d in rows]

def delete(owner: str, check_id: int):
    run("DELETE FROM checks WHERE id = ? AND owner = ?", (check_id, owner))
