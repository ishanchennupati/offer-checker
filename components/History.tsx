"use client";
import { useEffect, useState } from "react";

export type Item = { id: number; at: number; summary?: string; result: string; company: string | null; reasons: string[];
  sources: { url: string; title: string; site: string; kind: string }[]; answers: { q: string; a: string }[] };

let temp = "";
export function owner() {
  const fresh = () => Array.from(crypto.getRandomValues(new Uint8Array(16)), b => b.toString(16).padStart(2, "0")).join("");
  try {
    let id = localStorage.getItem("owner");
    if (!id) localStorage.setItem("owner", (id = fresh()));
    return id;
  } catch {
    return (temp ||= fresh());
  }
}

export default function History({ version, busy, onOpen, onNew }: { version: number; busy: boolean; onOpen: (i: Item) => void; onNew: () => void }) {
  const [items, setItems] = useState<Item[]>([]);
  const [error, setError] = useState("");

  async function load(remove?: number) {
    try {
      const headers = { "X-Owner": owner() };
      if (remove !== undefined && !(await fetch(`/api/history/${remove}`, { method: "DELETE", headers })).ok) throw new Error();
      const res = await fetch("/api/history", { headers });
      if (!res.ok) throw new Error();
      setItems(await res.json());
      setError("");
    } catch {
      setError("Couldn't load or change your history. Try again.");
    }
  }
  const [open, setOpen] = useState(false);
  useEffect(() => { setOpen(matchMedia("(min-width: 900px)").matches); }, []);
  useEffect(() => { load(); }, [version]);

  return (
    <aside className="side" data-lenis-prevent>
      <button type="button" onClick={onNew} disabled={busy}>New check</button>
      <details open={open} onToggle={e => setOpen(e.currentTarget.open)}>
        <summary>Past checks ({items.length})</summary>
        {error && <p>{error}</p>}
        {!error && !items.length && <p>Your verdicts will appear here.</p>}
        {items.map(i => (
          <div className="past" key={i.id}>
            <button type="button" onClick={() => onOpen(i)} disabled={busy}>
              <b>{i.company ?? "Unknown company"}</b><br />
              <small>{i.result}, {new Date(i.at * 1000).toLocaleDateString("en-IN")}</small>
            </button>
            <button type="button" aria-label={`Delete check for ${i.company ?? "unknown company"}`} onClick={() => load(i.id)}>×</button>
          </div>
        ))}
        <small>Kept 90 days: company, result, source links and Yes/No answers. Not your messages or files.</small>
      </details>
    </aside>
  );
}
