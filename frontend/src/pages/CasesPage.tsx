import { useState } from "react";
import { Link } from "react-router-dom";
import { Empty, ErrorBox, Loading } from "../components/StateViews";
import { RISK_COLOR, fmtDate } from "../components/risk";
import { useAsync, useDebounced } from "../hooks/useAsync";
import { api } from "../services/api";

const PAGE = 10;

export default function CasesPage() {
  const [q, setQ] = useState("");
  const [type, setType] = useState("");
  const [category, setCategory] = useState("");
  const [offset, setOffset] = useState(0);
  const dq = useDebounced(q);
  const { data, error, loading, reload } = useAsync(() => api.history({ q: dq, type, category, limit: PAGE, offset }), [dq, type, category, offset]);
  const filtered = Boolean(dq || type || category);

  return (
    <div className="arrive">
      <h1 className="m-0 text-4xl">Case history</h1>
      <p className="mt-2 mb-6 text-dim">Every analysis is saved here so you can reopen it or download its report.</p>
      <div className="panel grid gap-3 p-4 md:grid-cols-[2fr_1fr_1fr]">
        <div>
          <label htmlFor="q" className="mb-1 block text-xs text-dim">Search</label>
          <input id="q" className="field" value={q} placeholder="Search findings or text" onChange={(e) => { setQ(e.target.value); setOffset(0); }} />
        </div>
        <div>
          <label htmlFor="t" className="mb-1 block text-xs text-dim">Type</label>
          <select id="t" className="field" value={type} onChange={(e) => { setType(e.target.value); setOffset(0); }}>
            <option value="">All types</option><option value="message">Message</option><option value="url">URL</option>
          </select>
        </div>
        <div>
          <label htmlFor="c" className="mb-1 block text-xs text-dim">Risk category</label>
          <select id="c" className="field" value={category} onChange={(e) => { setCategory(e.target.value); setOffset(0); }}>
            <option value="">All categories</option>
            {["Low indicators", "Moderate", "High", "Critical"].map((c) => <option key={c}>{c}</option>)}
          </select>
        </div>
      </div>

      <div className="mt-4">
        {loading && <Loading label="Loading cases" />}
        {error && <ErrorBox message={error} onRetry={reload} />}
        {data && !loading && data.items.length === 0 && (
          <Empty title={filtered ? "No cases match these filters" : "No cases yet"}>
            {filtered ? "Clear the search or filters to see everything." : "Run a message or URL analysis and it will be saved here."}
          </Empty>
        )}
        {data && data.items.length > 0 && (
          <ul className="m-0 grid list-none gap-2 p-0">
            {data.items.map((c) => (
              <li key={c.id}>
                <Link to={`/cases/${c.id}`} className="panel block p-4 text-mist no-underline hover:border-blue">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-display">#{c.id} · {c.analysis_type === "url" ? "URL" : "Message"}{c.source === "screenshot" ? " (screenshot)" : ""}</span>
                    <span className="text-sm" style={{ color: RISK_COLOR[c.risk_category] }}>{c.risk_category} · {c.risk_score.toFixed(0)}/100</span>
                  </div>
                  <p className="mt-1 mb-0 truncate text-sm text-dim">{c.input_excerpt || c.summary}</p>
                  <p className="mt-1 mb-0 text-xs text-dim">{fmtDate(c.created_at)}{c.top_findings.length ? " · " + c.top_findings.join(", ") : ""}</p>
                </Link>
              </li>
            ))}
          </ul>
        )}
        {data && data.total > PAGE && (
          <div className="mt-4 flex items-center justify-between text-sm text-dim">
            <button className="btn-ghost" disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - PAGE))}>Previous</button>
            <span>{offset + 1}–{Math.min(offset + PAGE, data.total)} of {data.total}</span>
            <button className="btn-ghost" disabled={offset + PAGE >= data.total} onClick={() => setOffset(offset + PAGE)}>Next</button>
          </div>
        )}
      </div>
    </div>
  );
}
