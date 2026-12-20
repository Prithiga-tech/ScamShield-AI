import type { Evaluation } from "../types/api";

const pct = (v: number | null | undefined) => (v === null || v === undefined ? "n/a" : `${(v * 100).toFixed(1)}%`);

export default function MetricsPanel({ evaluation, modelAvailable }: { evaluation: Evaluation; modelAvailable: boolean }) {
  if (evaluation.status !== "evaluated") {
    return (
      <div className="panel p-5">
        <h3 className="m-0 text-lg">Model evaluation</h3>
        <p className="mt-3 mb-1 font-display text-3xl text-dim">Not evaluated</p>
        <p className="m-0 text-sm text-dim">
          {modelAvailable
            ? "The model is loaded but no evaluation report exists."
            : "No trained model was found. Rules still work on their own. Train one with python -m app.ml.train."}
        </p>
      </div>
    );
  }
  const m = evaluation.test_metrics;
  const cm = m.confusion_matrix;
  const rows: [string, string][] = [
    ["Precision", pct(m.precision)],
    ["Recall", pct(m.recall)],
    ["F1-score", pct(m.f1)],
    ["False-positive rate", pct(m.false_positive_rate)],
  ];
  return (
    <div className="panel p-5">
      <h3 className="m-0 text-lg">Model evaluation</h3>
      <p className="mt-1 mb-4 text-xs text-dim">
        Held-out test split, {m.n_samples} messages · TF-IDF + Logistic Regression
      </p>
      <div className="grid gap-5 sm:grid-cols-2">
        <dl className="m-0 grid grid-cols-2 gap-x-4 gap-y-3">
          {rows.map(([k, v]) => (
            <div key={k}>
              <dt className="text-xs text-dim">{k}</dt>
              <dd className="m-0 font-display text-2xl text-cyan">{v}</dd>
            </div>
          ))}
        </dl>
        <div>
          <p className="m-0 mb-2 text-xs text-dim">Confusion matrix (rows: actual, columns: predicted)</p>
          <table className="w-full border-collapse text-center text-sm" aria-label="Confusion matrix">
            <thead>
              <tr className="text-dim">
                <th />
                <th className="p-1 font-normal">Legit</th>
                <th className="p-1 font-normal">Scam</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <th className="pr-2 text-left font-normal text-dim">Legit</th>
                <td className="rounded border border-line bg-ok/15 p-2">{cm.tn}</td>
                <td className="rounded border border-line bg-danger/15 p-2">{cm.fp}</td>
              </tr>
              <tr>
                <th className="pr-2 text-left font-normal text-dim">Scam</th>
                <td className="rounded border border-line bg-danger/15 p-2">{cm.fn}</td>
                <td className="rounded border border-line bg-ok/15 p-2">{cm.tp}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
      <p className="mt-4 mb-0 rounded-lg border border-warn/40 bg-warn/10 p-3 text-xs">
        Small synthetic starter dataset ({evaluation.dataset.n_total} messages). These figures have wide uncertainty and likely overstate real-world accuracy.
        Probabilities are not calibrated.
      </p>
    </div>
  );
}
