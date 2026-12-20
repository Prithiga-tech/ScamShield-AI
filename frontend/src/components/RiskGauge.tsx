import { RISK_COLOR } from "./risk";
import type { RiskCategory } from "../types/api";

const R = 90;
const LEN = Math.PI * R;

export default function RiskGauge({ score, category }: { score: number; category: RiskCategory }) {
  const pct = Math.max(0, Math.min(100, score));
  const color = RISK_COLOR[category];
  const ticks = Array.from({ length: 21 }, (_, i) => i);
  return (
    <figure className="m-0 flex flex-col items-center" aria-label={`Heuristic risk score ${pct.toFixed(0)} out of 100, category ${category}`}>
      <svg viewBox="0 0 220 136" className="w-full max-w-[300px]" role="img" aria-hidden="true">
        <defs>
          <linearGradient id="gaugeTrack" x1="0" x2="1">
            <stop offset="0%" stopColor="#3de0ff" />
            <stop offset="55%" stopColor="#5b8dff" />
            <stop offset="100%" stopColor="#a184ff" />
          </linearGradient>
        </defs>
        {ticks.map((i) => {
          const a = Math.PI - (i / 20) * Math.PI;
          const x1 = 110 + Math.cos(a) * 102;
          const y1 = 114 - Math.sin(a) * 102;
          const x2 = 110 + Math.cos(a) * (i % 5 === 0 ? 112 : 108);
          const y2 = 114 - Math.sin(a) * (i % 5 === 0 ? 112 : 108);
          return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke="#2b3d70" strokeWidth={i % 5 === 0 ? 2 : 1} />;
        })}
        <path d="M 20 114 A 90 90 0 0 1 200 114" fill="none" stroke="#17264f" strokeWidth="14" strokeLinecap="round" />
        <path
          d="M 20 114 A 90 90 0 0 1 200 114"
          fill="none"
          stroke="url(#gaugeTrack)"
          strokeWidth="14"
          strokeLinecap="round"
          className="gauge-arc"
          strokeDasharray={LEN}
          strokeDashoffset={LEN * (1 - pct / 100)}
        />
        <text x="110" y="100" textAnchor="middle" fontSize="42" fontWeight="700" fill="#e8edff" style={{ fontFamily: "var(--font-display)" }}>
          {pct.toFixed(0)}
        </text>
        <text x="110" y="124" textAnchor="middle" fontSize="10.5" fill="#9aa8cf">
          heuristic risk score / 100
        </text>
      </svg>
      <figcaption className="mt-1 rounded-full px-3 py-1 text-sm font-semibold" style={{ color, border: `1px solid ${color}55`, background: `${color}14` }}>
        {category}
      </figcaption>
    </figure>
  );
}
