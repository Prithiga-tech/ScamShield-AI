import type { RiskCategory } from "../types/api";

export const RISK_COLOR: Record<RiskCategory, string> = {
  "Low indicators": "#3de0b4",
  Moderate: "#f5b94a",
  High: "#ff8a4c",
  Critical: "#ff6277",
};

export const SEVERITY_COLOR: Record<string, string> = {
  info: "#5b8dff",
  low: "#3de0ff",
  medium: "#f5b94a",
  high: "#ff6277",
};

export const fmtDate = (iso: string) =>
  new Date(iso).toLocaleString(undefined, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
