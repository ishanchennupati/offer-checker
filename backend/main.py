from fastapi import FastAPI, Header, HTTPException, UploadFile
import history
from pydantic import BaseModel, Field
from conversation import turn
from decide import decide, summarise
from domains import check_domains
from pdf import read_file
from research import company_name, judge, search
from rules import check, check_call

app = FastAPI()
MAX_BYTES = 5 * 1024 * 1024

class Case(BaseModel):
    text: str = Field(default="", max_length=20000)
    company: str = Field(default="", max_length=80)
    answers: list[str] = Field(default=[], max_length=10)
    rows: list[dict] = Field(default=[], max_length=10)

@app.post("/read")
def read(file: UploadFile):
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "The file is over 5 MB.")
    try:
        return {"text": read_file(data)[:18000]}
    except ValueError as e:
        raise HTTPException(422, str(e))

def run_check(case: Case):
    domain, notes = check_domains(case.text)
    findings = check(case.text)["findings"] + domain
    seen = {f["id"] for f in findings}
    findings += [f for f in check_call(case.answers)["findings"] if f["id"] not in seen]
    company, sources = case.company.strip() or None, []
    try:
        if not company and case.text:
            company = company_name(case.text)
        if company:
            sources = search(company)
            sources = judge(company, sources) if sources else []
    except RuntimeError as e:
        notes.append(str(e))
        sources = [{**s, "kind": "unchecked", "quote": ""} for s in sources]
    except Exception:
        notes.append("The online check failed, so the sources are not judged.")
        sources = [{**s, "kind": "unchecked", "quote": ""} for s in sources]
    result, why = decide(findings, sources, company)
    order = ["complaint", "impersonation", "positive", "official", "unchecked"]
    sources = sorted(sources, key=lambda s: order.index(s["kind"]))
    complaints = sum(s["kind"] == "complaint" for s in sources)
    return {"result": result, "summary": summarise(result, findings, complaints), "why": why, "company": company, "findings": findings, "notes": notes,
            "sources": [{k: v for k, v in s.items() if k != "content"} for s in sources]}

class Turn(BaseModel):
    case: dict = {}
    message: str = Field(default="", max_length=20000)
    tap: str = Field(default="", max_length=10)

@app.post("/turn")
def next_turn(t: Turn):
    return turn(t.case, t.message, t.tap)

@app.post("/check")
def check_route(case: Case, x_owner: str = Header(default="")):
    result = run_check(case)
    if history.valid(x_owner):
        try:
            history.save(x_owner, result, case.rows)
        except Exception:
            result["notes"].append("This result couldn't be saved to your history.")
    return result

@app.get("/history")
def past_checks(x_owner: str = Header(default="")):
    return history.listing(x_owner) if history.valid(x_owner) else []

@app.delete("/history/{check_id}")
def delete_check(check_id: int, x_owner: str = Header(default="")):
    if history.valid(x_owner):
        history.delete(x_owner, check_id)
    return {"ok": True}
