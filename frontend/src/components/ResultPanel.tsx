
import { Link } from "react-router-dom";
import { api } from "../services/api";
import type { AnalysisResult, Finding } from "../types/api";
import RiskGauge from "./RiskGauge";
import { Notice } from "./StateViews";
import { SEVERITY_COLOR } from "./risk";

function SectionTitle({ children }: { children: React.ReactNode }) {
  return (
    <h3 className="mb-3 mt-8 border-b border-line pb-2 font-display text-lg font-semibold">
      {children}
    </h3>
  );
}

function FindingItem({ f }: { f: Finding }) {
  const color = SEVERITY_COLOR[f.severity] ?? "#5b8dff";
  const ev = Array.isArray(f.evidence)
    ? f.evidence
    : f.evidence
      ? [f.evidence]
      : [];

  return (
    <li
      className="rounded-xl border border-line bg-deep/70 p-4 transition-colors hover:border-cyan/40"
      style={{ borderLeft: `3px solid ${color}` }}
    >
      <div className="flex flex-wrap items-center gap-2">
        <h4 className="m-0 font-display text-base font-semibold">
          {f.title}
        </h4>
        <span
          className="rounded-full px-2 py-0.5 text-xs font-medium"
          style={{
            color,
            border: `1px solid ${color}66`,
            background: `${color}12`,
          }}
        >
          {f.severity === "info" ? "Context" : `${f.severity} signal`}
        </span>
        {f.weight > 0 && (
          <span className="text-xs text-dim">
            Weight {f.weight.toFixed(2)}
          </span>
        )}
      </div>

      <p className="mb-0 mt-2 text-sm leading-relaxed text-mist/90">
        {f.explanation}
      </p>

      {ev.length > 0 && (
        <div className="mt-3">
          <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-dim">
            Evidence detected
          </p>
          <div className="flex flex-wrap gap-2">
            {ev.map((e, i) => (
              <code
                key={i}
                className="break-all rounded-md bg-ink px-2 py-1 text-xs text-cyan"
              >
                {e}
              </code>
            ))}
          </div>
        </div>
      )}
    </li>
  );
}

export default function ResultPanel({
  result,
  caseId,
  saved = true,
  warning,
}: {
  result: AnalysisResult;
  caseId?: number | null;
  saved?: boolean;
  warning?: string | null;
}) {
  const warningCount = result.findings.filter(
    (f) => f.severity !== "info"
  ).length;

  return (
    <section
      className="arrive panel mt-6 p-5 md:p-6"
      aria-live="polite"
      aria-label="Analysis result"
    >
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="mb-1 text-xs font-semibold uppercase tracking-widest text-cyan">
            Analysis complete
          </p>
          <h2 className="m-0 font-display text-xl font-bold">
            Security assessment
          </h2>
        </div>
        {caseId && (
          <span className="rounded-full border border-line bg-deep px-3 py-1 text-xs text-dim">
            Case #{caseId}
          </span>
        )}
      </div>

      <div className="grid gap-6 rounded-2xl border border-line bg-ink/60 p-4 md:grid-cols-[280px_1fr] md:p-6">
        <div className="flex flex-col items-center justify-center gap-3">
          <RiskGauge
            score={result.risk_score}
            category={result.risk_category}
          />
          <p className="m-0 max-w-xs text-center text-xs leading-relaxed text-dim">
            A heuristic risk indicator, not a calibrated probability or a
            definitive verdict.
          </p>
        </div>

        <div className="flex flex-col justify-center">
          <p className="mb-2 text-xs font-semibold uppercase tracking-widest text-dim">
            Assessment summary
          </p>
          <h3 className="m-0 font-display text-xl font-semibold leading-snug">
            {result.summary}
          </h3>

          {result.language_hint && (
            <p className="mb-0 mt-3 text-sm text-dim">
              Language detected: {result.language_hint}
            </p>
          )}

          {result.analysis_type === "url" && (
            <div className="mt-4 rounded-xl border border-line bg-deep/70 p-3 text-sm">
              <p className="mb-2 font-semibold">URL information</p>
              <p className="mb-1 break-all text-dim">
                Host: <code className="text-cyan">{result.host}</code>
              </p>
              <p className="m-0 break-all text-dim">
                Registered domain:{" "}
                <code className="text-cyan">
                  {result.registered_domain}
                </code>
              </p>
            </div>
          )}

          <div className="mt-5 flex flex-wrap gap-3">
            {caseId && (
              <>
                <a
                  className="btn-primary no-underline"
                  href={api.reportUrl(caseId)}
                  download
                >
                  Download PDF report
                </a>
                <Link
                  className="btn-ghost no-underline"
                  to={`/cases/${caseId}`}
                >
                  View case details
                </Link>
              </>
            )}
          </div>

          {!saved && warning && (
            <div className="mt-4">
              <Notice tone="warn">{warning}</Notice>
            </div>
          )}
        </div>
      </div>

      {result.checks && (
        <>
          <SectionTitle>Verification checks</SectionTitle>
          <div className="grid gap-3 md:grid-cols-2">
            {Object.entries(result.checks).map(([k, v]) => (
              <div
                key={k}
                className="rounded-xl border border-line bg-deep/70 p-4"
              >
                <div className="flex items-center justify-between gap-2">
                  <p className="m-0 font-display text-sm font-semibold">
                    {k === "local_heuristics"
                      ? "Local heuristic checks"
                      : "External reputation check"}
                  </p>
                  <span
                    className={`rounded-full px-2 py-1 text-xs ${
                      v.performed
                        ? "bg-ok/10 text-ok"
                        : "bg-deep text-dim"
                    }`}
                  >
                    {v.performed ? "Performed" : "Not performed"}
                  </span>
                </div>
                <p className="mb-0 mt-2 text-sm leading-relaxed text-dim">
                  {v.note}
                </p>
              </div>
            ))}
          </div>
        </>
      )}

      <SectionTitle>Why this score?</SectionTitle>

      <p className="mb-3 text-sm text-dim">
        {warningCount} warning indicator{warningCount === 1 ? "" : "s"}{" "}
        detected. Review the evidence below before making a decision.
      </p>

      {warningCount === 0 && (
        <div className="mb-3">
          <Notice>
            No warning indicators were triggered. That does not prove this is
            genuine. Verify unexpected requests through an official channel.
          </Notice>
        </div>
      )}

      <ul className="m-0 grid list-none gap-3 p-0">
        {result.findings.map((f) => (
          <FindingItem key={f.id} f={f} />
        ))}
      </ul>

      {result.components && (
        <>
          <SectionTitle>How the score was calculated</SectionTitle>
          <div className="grid gap-3 md:grid-cols-2">
            {result.components.map((c) => (
              <div
                key={c.name}
                className="rounded-xl border border-line bg-deep/70 p-4"
              >
                <div className="flex items-start justify-between gap-3">
                  <p className="m-0 font-display text-sm font-semibold">
                    {c.label}
                  </p>
                  <p className="m-0 font-display text-xl font-bold text-cyan">
                    {c.score === null ? "Unavailable" : c.score.toFixed(1)}
                  </p>
                </div>

                <p className="mb-0 mt-2 text-xs text-dim">
                  Contribution to final score:{" "}
                  {Math.round(c.weight_in_final * 100)}%
                </p>

                {c.note && (
                  <p className="mb-0 mt-2 text-sm leading-relaxed text-dim">
                    {c.note}
                  </p>
                )}

                {c.top_terms && c.top_terms.length > 0 && (
                  <div className="mt-3">
                    <p className="mb-2 text-xs font-semibold text-dim">
                      Words influencing the model
                    </p>
                    <div className="flex flex-wrap gap-2">
                      {c.top_terms.map((t) => (
                        <span
                          key={t.term}
                          className="rounded-md bg-ink px-2 py-1 text-xs text-cyan"
                        >
                          {t.term}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </>
      )}

      {result.links && result.links.length > 0 && (
        <>
          <SectionTitle>
            Links found — inspected as text only
          </SectionTitle>
          <Notice>
            Links are analysed as text. ScamShield AI does not open or visit
            these URLs.
          </Notice>
          <ul className="m-0 mt-3 list-none space-y-2 p-0">
            {result.links.map((l) => (
              <li
                key={l.url}
                className="flex flex-col justify-between gap-2 rounded-xl border border-line bg-deep/70 p-3 sm:flex-row sm:items-center"
              >
                <code className="break-all text-sm text-cyan">
                  {l.url}
                </code>
                <span className="shrink-0 text-xs text-dim">
                  {l.risk_category} · Score {l.risk_score.toFixed(0)}
                </span>
              </li>
            ))}
          </ul>
        </>
      )}

      <SectionTitle>Recommended next steps</SectionTitle>
      <ul className="m-0 space-y-2 pl-5 text-sm leading-relaxed text-mist/90">
        {result.recommendations.map((r) => (
          <li key={r}>{r}</li>
        ))}
      </ul>

      <div className="mt-6 rounded-xl border border-line bg-deep/50 p-4">
        <p className="m-0 text-xs leading-relaxed text-dim">
          <strong className="text-mist">Important:</strong> ScamShield AI is a
          decision-support tool. It does not replace expert investigation, and
          no score proves that a message or link is safe or fraudulent. Always
          verify sensitive requests through official channels.
        </p>
      </div>
    </section>
  );
}
