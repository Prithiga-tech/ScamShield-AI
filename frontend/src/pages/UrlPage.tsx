import { useState } from "react";
import ResultPanel from "../components/ResultPanel";
import { ErrorBox } from "../components/StateViews";
import { api } from "../services/api";
import type { AnalysisResponse } from "../types/api";

const EXAMPLES = [
  { label: "Look-alike login", url: "http://paypa1-login.com/verify/account" },
  { label: "Brand in subdomain", url: "https://paypal.com.secure-check.xyz/login" },
  { label: "Raw IP address", url: "http://192.168.10.5/update.php" },
  { label: "Shortened link", url: "https://bit.ly/3abcdEf" },
  { label: "Ordinary site", url: "https://www.wikipedia.org/" },
];

export default function UrlPage() {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [res, setRes] = useState<AnalysisResponse | null>(null);

  async function run() {
    setLoading(true);
    setError(null);
    try {
      setRes(await api.analyzeUrl(url.trim()));
    } catch (e) {
      setRes(null);
      setError(e instanceof Error ? e.message : "Analysis failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="arrive">
      <h1 className="m-0 text-4xl">URL analyzer</h1>
      <p className="mt-2 mb-6 max-w-[62ch] text-dim">
        The link is examined as text only. This tool never opens it, follows redirects or contacts the site. HTTPS is shown as context, not as proof of legitimacy.
      </p>
      <div className="panel p-5">
        <label htmlFor="url" className="mb-2 block text-sm font-medium">Link to check</label>
        <div className="flex flex-col gap-3 sm:flex-row">
          <input
            id="url" className="field" value={url} maxLength={2048} inputMode="url" autoComplete="off" spellCheck={false}
            onChange={(e) => setUrl(e.target.value)} onKeyDown={(e) => e.key === "Enter" && url.trim() && !loading && run()}
            placeholder="https://example.com/login"
          />
          <button className="btn-primary shrink-0" onClick={run} disabled={!url.trim() || loading}>
            {loading ? "Analysing…" : "Analyse link"}
          </button>
        </div>
        <div className="mt-4 flex flex-wrap items-center gap-2">
          <span className="text-xs text-dim">Try an example:</span>
          {EXAMPLES.map((ex) => (
            <button key={ex.label} className="chip" onClick={() => { setUrl(ex.url); setRes(null); setError(null); }}>
              {ex.label}
            </button>
          ))}
        </div>
      </div>
      {error && <div className="mt-4"><ErrorBox message={error} /></div>}
      {res && <ResultPanel result={res.result} caseId={res.case_id} saved={res.saved} warning={res.warning} />}
    </div>
  );
}
