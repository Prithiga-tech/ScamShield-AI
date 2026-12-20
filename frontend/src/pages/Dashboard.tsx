
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Area,
  AreaChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Link } from "react-router-dom";
import MetricsPanel from "../components/MetricsPanel";
import { Empty, ErrorBox, Loading } from "../components/StateViews";
import { RISK_COLOR, fmtDate } from "../components/risk";
import { useAsync } from "../hooks/useAsync";
import { api } from "../services/api";

const shortcuts = [
  {
    title: "Message analysis",
    description: "Check suspicious texts, emails and messages.",
    to: "/message",
    number: "01",
    accent: "text-cyan",
  },
  {
    title: "URL inspection",
    description: "Inspect suspicious links without opening them.",
    to: "/url",
    number: "02",
    accent: "text-blue",
  },
  {
    title: "Screenshot scan",
    description: "Extract and examine text from screenshots.",
    to: "/screenshot",
    number: "03",
    accent: "text-violet",
  },
];

export default function Dashboard() {
  const { data, error, loading, reload } = useAsync(
    () => api.metrics(),
    []
  );

  if (loading) return <Loading label="Loading overview" />;
  if (error || !data) {
    return <ErrorBox message={error ?? "No data."} onRetry={reload} />;
  }

  const last14 = data.activity.reduce((sum, day) => sum + day.total, 0);
  const ev = data.model.evaluation;

  const stats: [string, string, string][] = [
    ["Total analyses", String(data.total_analyses), "All-time scans"],
    [
      "Suspicious detections",
      String(data.suspicious_detections),
      "Risk score of 50 or higher",
    ],
    ["Last 14 days", String(last14), "Recent analyses"],
    [
      "Model F1 score",
      ev.status === "evaluated"
        ? `${(ev.test_metrics.f1 * 100).toFixed(1)}%`
        : "N/A",
      ev.status === "evaluated"
        ? "Held-out test split"
        : "Model not evaluated",
    ],
  ];

  const activity = data.activity.map((day) => ({
    ...day,
    day: day.date.slice(5),
  }));

  return (
    <div className="arrive space-y-7">
      {/* Header */}
      <header className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-cyan">
            Security intelligence dashboard
          </p>
          <h1 className="m-0 font-display text-3xl font-semibold tracking-tight md:text-4xl">
            Threat overview
          </h1>
          <p className="mb-0 mt-3 max-w-[58ch] text-sm leading-relaxed text-dim">
            Analyse suspicious messages, links and screenshots.
            Understand risk indicators and make more informed security decisions.
          </p>
        </div>

        <Link
          to="/message"
          className="btn-primary inline-flex w-fit items-center gap-2 text-sm no-underline"
        >
          <span aria-hidden="true">+</span>
          New analysis
        </Link>
      </header>

      {/* Quick actions */}
      <section aria-label="Quick analysis tools">
        <div className="mb-3 flex items-center justify-between">
          <h2 className="m-0 text-lg font-semibold">Analysis tools</h2>
          <span className="text-xs text-dim">Choose an analysis type</span>
        </div>

        <div className="grid gap-3 md:grid-cols-3">
          {shortcuts.map((item) => (
            <Link
              key={item.to}
              to={item.to}
              className="panel group p-5 no-underline transition duration-200 hover:-translate-y-1 hover:border-blue"
            >
              <div className="flex items-center justify-between">
                <span className={`text-xs font-semibold tracking-widest ${item.accent}`}>
                  {item.number}
                </span>
                <span className="text-dim transition group-hover:translate-x-1 group-hover:text-cyan">
                  →
                </span>
              </div>
              <h3 className="mb-2 mt-5 text-lg font-semibold text-mist">
                {item.title}
              </h3>
              <p className="m-0 text-sm leading-relaxed text-dim">
                {item.description}
              </p>
            </Link>
          ))}
        </div>
      </section>

      {/* Metrics */}
      <section aria-label="Key figures">
        <div className="mb-3 flex items-center justify-between">
          <h2 className="m-0 text-lg font-semibold">Security statistics</h2>
          <span className="text-xs text-dim">Overview</span>
        </div>

        <div className="panel grid grid-cols-2 divide-x divide-y divide-line md:grid-cols-4 md:divide-y-0">
          {stats.map(([label, value, hint], index) => (
            <div key={label} className="min-w-0 p-4 md:p-5">
              <p className="m-0 text-xs text-dim">{label}</p>
              <p
                className={`mb-0 mt-3 break-words font-display text-2xl font-semibold md:text-3xl ${
                  index === 3 && value === "N/A"
                    ? "text-dim"
                    : "text-cyan"
                }`}
              >
                {value}
              </p>
              <p className="mb-0 mt-2 text-xs leading-relaxed text-dim">
                {hint}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* Charts */}
      {data.total_analyses === 0 ? (
        <Empty title="No analyses yet">
          Your analysis activity will appear here. Start with the{" "}
          <Link to="/message" className="text-cyan">
            message analyzer
          </Link>{" "}
          or the{" "}
          <Link to="/url" className="text-cyan">
            URL analyzer
          </Link>.
        </Empty>
      ) : (
        <section aria-label="Analysis charts">
          <div className="mb-3">
            <h2 className="m-0 text-lg font-semibold">Activity insights</h2>
            <p className="mb-0 mt-1 text-xs text-dim">
              A visual summary of your recorded analyses.
            </p>
          </div>

          <div className="grid gap-5 lg:grid-cols-[3fr_2fr]">
            <section className="panel min-w-0 p-4 md:p-5" aria-label="Analysis history chart">
              <h3 className="m-0 text-base font-semibold">Analysis history</h3>
              <p className="mb-3 mt-1 text-xs text-dim">
                Daily analysis activity
              </p>
              <div style={{ height: 240 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart
                    data={activity}
                    margin={{ top: 5, right: 8, left: -20, bottom: 0 }}
                  >
                    <defs>
                      <linearGradient id="gTotal" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stopColor="#5b8dff" stopOpacity={0.55} />
                        <stop offset="100%" stopColor="#5b8dff" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid stroke="#1b2a55" vertical={false} />
                    <XAxis dataKey="day" stroke="#9aa8cf" fontSize={11} tickLine={false} />
                    <YAxis stroke="#9aa8cf" fontSize={11} allowDecimals={false} tickLine={false} axisLine={false} />
                    <Tooltip
                      contentStyle={{
                        background: "#0b1531",
                        border: "1px solid #22335f",
                        borderRadius: 8,
                      }}
                    />
                    <Area
                      type="monotone"
                      dataKey="total"
                      name="All analyses"
                      stroke="#5b8dff"
                      fill="url(#gTotal)"
                      strokeWidth={2}
                    />
                    <Area
                      type="monotone"
                      dataKey="suspicious"
                      name="Suspicious"
                      stroke="#a184ff"
                      fill="none"
                      strokeWidth={2}
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </section>

            <section className="panel min-w-0 p-4 md:p-5" aria-label="Risk distribution chart">
              <h3 className="m-0 text-base font-semibold">Risk distribution</h3>
              <p className="mb-3 mt-1 text-xs text-dim">
                Analyses grouped by risk category
              </p>
              <div style={{ height: 240 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={data.risk_distribution}
                    margin={{ top: 5, right: 8, left: -20, bottom: 0 }}
                  >
                    <CartesianGrid stroke="#1b2a55" vertical={false} />
                    <XAxis dataKey="category" stroke="#9aa8cf" fontSize={10} tickLine={false} />
                    <YAxis stroke="#9aa8cf" fontSize={11} allowDecimals={false} tickLine={false} axisLine={false} />
                    <Tooltip
                      cursor={{ fill: "#17264f" }}
                      contentStyle={{
                        background: "#0b1531",
                        border: "1px solid #22335f",
                        borderRadius: 8,
                      }}
                    />
                    <Bar dataKey="count" name="Cases" radius={[6, 6, 0, 0]}>
                      {data.risk_distribution.map((item) => (
                        <Cell
                          key={item.category}
                          fill={RISK_COLOR[item.category]}
                        />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>
          </div>
        </section>
      )}

      {/* Model and recent activity */}
      <section className="grid gap-5 lg:grid-cols-2">
        <MetricsPanel
          evaluation={ev}
          modelAvailable={data.model.available}
        />

        <section className="panel min-w-0 p-5" aria-label="Recent activity">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="m-0 text-lg font-semibold">Recent activity</h2>
              <p className="mb-0 mt-1 text-xs text-dim">
                Your latest analysis records
              </p>
            </div>
            <Link
              to="/cases"
              className="text-xs text-cyan no-underline hover:underline"
            >
              View all →
            </Link>
          </div>

          {data.recent.length === 0 ? (
            <p className="m-0 text-sm text-dim">
              Analyses you run will appear here.
            </p>
          ) : (
            <ul className="m-0 list-none space-y-2 p-0">
              {data.recent.map((item) => (
                <li key={item.id}>
                  <Link
                    to={`/cases/${item.id}`}
                    className="flex items-center justify-between gap-3 rounded-lg border border-line bg-deep/70 px-3 py-3 text-sm text-mist no-underline transition hover:border-blue hover:bg-raise"
                  >
                    <span className="min-w-0 truncate">
                      <span className="text-dim">
                        #{item.id} · {item.analysis_type}
                      </span>
                      <span className="block truncate pt-1">
                        {item.summary}
                      </span>
                    </span>
                    <span
                      className="shrink-0 text-right text-xs"
                      style={{ color: RISK_COLOR[item.risk_category] }}
                    >
                      <span className="block font-semibold">
                        {item.risk_category}
                      </span>
                      <span className="mt-1 block text-dim">
                        {fmtDate(item.created_at)}
                      </span>
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          )}

          <div className="mt-5 border-t border-line pt-4">
            <p className="m-0 text-xs leading-relaxed text-dim">
              OCR: {data.ocr.available ? "Available" : `Unavailable. ${data.ocr.reason ?? ""}`}
            </p>
            <p className="mb-0 mt-2 text-xs leading-relaxed text-dim">
              External reputation:{" "}
              {data.external_reputation.configured
                ? "Configured"
                : "Not configured · Local heuristics only"}
            </p>
          </div>
        </section>
      </section>

      {/* Responsible-use note */}
      <footer className="rounded-xl border border-line bg-deep/50 px-4 py-3">
        <p className="m-0 text-xs leading-relaxed text-dim">
          ScamShield AI provides defensive decision support. Risk scores are
          heuristic assessments, not guarantees or calibrated probabilities.
          Always verify suspicious requests through trusted channels.
        </p>
      </footer>
    </div>
  );
}
