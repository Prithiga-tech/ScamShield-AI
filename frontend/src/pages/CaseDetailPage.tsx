import { Link, useParams } from "react-router-dom";
import ResultPanel from "../components/ResultPanel";
import { ErrorBox, Loading } from "../components/StateViews";
import { fmtDate } from "../components/risk";
import { useAsync } from "../hooks/useAsync";
import { api } from "../services/api";

export default function CaseDetailPage() {
  const { id } = useParams();
  const caseId = Number(id);
  const { data, error, loading, reload } = useAsync(() => (Number.isInteger(caseId) && caseId > 0 ? api.historyItem(caseId) : Promise.reject(new Error("Invalid case number."))), [caseId]);
  return (
    <div className="arrive">
      <Link to="/cases" className="text-sm text-cyan">Back to case history</Link>
      {loading && <Loading label="Loading case" />}
      {error && <div className="mt-4"><ErrorBox message={error} onRetry={reload} /></div>}
      {data && (
        <>
          <h1 className="mt-3 mb-1 text-4xl">Case #{data.id}</h1>
          <p className="m-0 text-dim">{data.analysis_type === "url" ? "URL analysis" : "Message analysis"} · {fmtDate(data.created_at)} · source: {data.source}</p>
          {data.input_excerpt && <p className="mt-3 mb-0 break-all rounded-lg border border-line bg-deep/70 p-3 text-sm text-dim">Excerpt: {data.input_excerpt}</p>}
          <ResultPanel result={data.result} caseId={data.id} />
        </>
      )}
    </div>
  );
}
