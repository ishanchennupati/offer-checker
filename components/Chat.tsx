"use client";
import { useEffect, useRef, useState } from "react";
import gsap from "gsap";
import History, { owner, type Item } from "./History";

type Finding = { reason: string; evidence: string };
type Source = { url: string; title: string; snippet: string; site: string; kind: string; quote: string };
type Row = { q: string; a: string; said: string };
type Verdict = { summary?: string; rows?: Row[]; messages?: string[]; result: string; why: string[]; company: string | null; findings: Finding[]; notes: string[]; sources: Source[] };
type Msg = { kind: "me"; text: string } | { kind: "say"; text: string } | ({ kind: "result" } & Verdict);

const labels: Record<string, string> = { complaint: "Complaint", impersonation: "Impersonation warning", positive: "Good experience", official: "Company page", unchecked: "Not judged" };
const json = (body: object): RequestInit => ({ method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

async function api(url: string, init: RequestInit) {
  const res = await fetch(url, init).catch(() => null);
  const data = await res?.json().catch(() => null);
  if (!res?.ok || !data) throw new Error(typeof data?.detail === "string" ? data.detail : "I couldn't reach the checker, so this is NOT checked.");
  return data;
}

function Card({ s }: { s: Source }) {
  return (
    <a className="source" href={s.url} target="_blank" rel="noopener noreferrer">
      <small className={s.kind}>{labels[s.kind]} on {s.site}</small>
      <b>{s.title}</b>
      <span>{s.quote ? `“${s.quote}”` : s.snippet}</span>
    </a>
  );
}

function Typed({ text }: { text: string }) {
  const [n, setN] = useState(0);
  useEffect(() => {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return setN(text.length);
    const t = setInterval(() => setN(v => { if (v >= text.length) clearInterval(t); return v + 3; }), 16);
    return () => clearInterval(t);
  }, [text]);
  return <>{text.slice(0, n)}</>;
}

function Bubble({ m }: { m: Msg }) {
  if (m.kind === "me") return <div className="msg me">{m.text}</div>;
  if (m.kind === "say") return <div className="msg"><Typed text={m.text} /></div>;
  const bad = m.result === "Likely scam" || m.result === "High risk";
  return (
    <div className="msg card">
      <div className={`stamp ${bad ? "high" : ""}`}>{m.result}</div>
      {m.company && <p>Company checked: <b>{m.company}</b></p>}
      {m.summary && <p className="line"><b>{m.summary}</b></p>}
      <p className="line">{bad ? "Don't pay or share anything. Already did? Call 1930 or report at cybercrime.gov.in." : "Confirm with the company through contacts on its official site."}</p>
      {m.notes.map(n => <p className="line" key={n}>{n}</p>)}
      <details>
        <summary>Why? See reasons and sources</summary>
        {!!m.rows?.length && (
          <table>
            <thead><tr><th>Question</th><th>Your answer</th></tr></thead>
            <tbody>{m.rows.map(r => <tr key={r.q}><td>{r.q}</td><td><b>{r.a}</b>{r.said && <><br />“{r.said}”</>}</td></tr>)}</tbody>
          </table>
        )}
        {m.why.filter(w => !(m.rows?.length && w.startsWith("From your answer"))).map(w => <p key={w}>{w}</p>)}
        {!!m.messages?.length && <details><summary>Everything you sent</summary>{m.messages.map((x, i) => <p key={i}>{x}</p>)}</details>}
        {m.sources.map(x => <Card key={x.url} s={x} />)}
      </details>
    </div>
  );
}

type Chip = { label: string; value: string };
type Case = { text?: string; company?: string; messages?: string[] };

export default function Chat() {
  const [msgs, setMsgs] = useState<Msg[]>([]);
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState("");
  const [chips, setChips] = useState<Chip[]>([]);
  const [started, setStarted] = useState(false);
  const box = useRef<{ case: Case; answers: string[]; rows: Row[] }>({ case: {}, answers: [], rows: [] });
  const [saved, setSaved] = useState(0);
  const log = useRef<HTMLDivElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const add = (m: Msg) => setMsgs(all => [...all, m]);

  useEffect(() => {
    const el = log.current?.lastElementChild;
    if (!el || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    gsap.from(el, { y: 14, opacity: 0, duration: 0.35 });
    const stamp = el.querySelector(".stamp");
    const lines = el.querySelectorAll(".line, .source");
    if (lines.length) gsap.from(lines, { opacity: 0, y: 8, stagger: 0.08, delay: 0.3 });
    if (stamp) gsap.from(stamp, { scale: 1.8, rotate: -12, duration: 0.45, ease: "back.out(2)" });
    el.scrollIntoView({ behavior: "smooth", block: "start" });
  }, [msgs]);

  async function guard(work: () => Promise<void>) {
    try { await work(); }
    catch (e) { add({ kind: "say", text: (e as Error).message }); }
    finally { setStatus(""); }
  }

  async function step(message: string, tap = "") {
    setStatus(tap ? "Noted" : "Reading that");
    const data = await api("/api/turn", json({ case: box.current.case, message, tap }));
    box.current = { case: data.case, answers: data.answers, rows: data.summary };
    setChips(data.chips);
    setStarted(true);
    add({ kind: "say", text: data.reply });
  }

  function choose(c: Chip) {
    if (status) return;
    add({ kind: "me", text: c.label });
    setChips([]);
    guard(() => step("", c.value));
  }

  function getVerdict() {
    if (status) return;
    const { case: c, answers, rows } = box.current;
    add({ kind: "me", text: "Get verdict" });
    guard(async () => {
      setStatus("Searching the web and checking each source");
      const data: Verdict = await api("/api/check", {
        ...json({ text: c.text ?? "", company: c.company ?? "", answers, rows: rows.map(({ q, a }) => ({ q, a })) }),
        headers: { "Content-Type": "application/json", "X-Owner": owner() },
      });
      setSaved(n => n + 1);
      add({ kind: "result", ...data, rows, messages: c.messages });
    });
  }

  function reset() {
    box.current = { case: {}, answers: [], rows: [] };
    setMsgs([]); setChips([]); setStarted(false);
  }

  function openPast(i: Item) {
    reset();
    add({ kind: "result", result: i.result, summary: i.summary, company: i.company, why: i.reasons, findings: [],
      notes: [`Saved result from ${new Date(i.at * 1000).toLocaleDateString("en-IN")}.`], rows: i.answers.map(a => ({ ...a, said: "" })),
      sources: i.sources.map(s => ({ ...s, snippet: "", quote: "" })) });
  }

  function send(e?: React.FormEvent) {
    e?.preventDefault();
    const body = text.trim(), upload = file;
    if (status || (!body && !upload)) return;
    add({ kind: "me", text: [body, upload?.name].filter(Boolean).join(" | ") });
    setText(""); setFile(null); setChips([]);
    if (input.current) input.current.value = "";
    guard(async () => {
      let full = body;
      if (upload) {
        setStatus("Reading your file");
        const form = new FormData();
        form.append("file", upload);
        const read = (await api("/api/read", { method: "POST", body: form })).text;
        // a file is always offer content, never a yes/no reply
        box.current.case = { ...box.current.case, text: `${box.current.case.text ?? ""}\n${read}`.trim().slice(0, 18000) };
        full = [body, read].join("\n").trim();
      }
      await step(full);
    });
  }

  return (
    <div>
      <History version={saved} busy={!!status} onOpen={openPast} onNew={reset} />
      <div ref={log} className="log" aria-live="polite">
        {msgs.map((m, i) => <Bubble key={i} m={m} />)}
        {status && <div className="msg typing">{status}<i /><i /><i /></div>}
      </div>
      <div className="chips">
        {chips.map(c => <button type="button" className="chip" key={c.value} onClick={() => choose(c)}>{c.label}</button>)}
        {started && <button type="button" onClick={getVerdict} disabled={!!status}>Get verdict</button>}
        {started && <button type="button" className="chip" onClick={reset} disabled={!!status}>New check</button>}
        {!started && <button type="button" className="chip" onClick={() => choose({ label: "I got a phone call", value: "call" })}>I got a phone call</button>}
      </div>
      <form onSubmit={send}>
        <textarea aria-label="Job offer message" placeholder="Paste the offer, or type your answer" value={text}
          onChange={e => setText(e.target.value)} onKeyDown={e => { if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) send(e); }} />
        <div className="row">
          <label className="file">{file ? file.name : "Add offer letter or screenshot"}
            <input ref={input} type="file" accept=".pdf,.png,.jpg,.jpeg" onChange={e => setFile(e.target.files?.[0] ?? null)} />
          </label>
          <button disabled={!!status}>Send</button>
        </div>
      </form>
    </div>
  );
}
