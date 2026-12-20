import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import MetricsPanel from "./MetricsPanel";
import ResultPanel from "./ResultPanel";
import RiskGauge from "./RiskGauge";
import { validateFile } from "../pages/ScreenshotPage";
import type { AnalysisResult } from "../types/api";

describe("MetricsPanel", () => {
  it("shows 'Not evaluated' instead of numbers when no evaluation exists", () => {
    render(<MetricsPanel evaluation={{ status: "not_evaluated" }} modelAvailable={false} />);
    expect(screen.getByText("Not evaluated")).toBeInTheDocument();
    expect(screen.queryByText(/%/)).toBeNull();
  });

  it("renders real metrics and the small-dataset caveat when evaluated", () => {
    render(
      <MetricsPanel
        modelAvailable
        evaluation={{
          status: "evaluated", trained_at: "x", serving_model: "logistic_regression",
          dataset: { n_total: 94, n_train: 70, n_test: 24, provenance: "synthetic" },
          test_metrics: { n_samples: 24, accuracy: 0.8, precision: 0.8333, recall: 0.8333, f1: 0.8333, false_positive_rate: 0.1667, confusion_matrix: { tn: 10, fp: 2, fn: 2, tp: 10 } },
          calibration: { validated: false, note: "" }, limitations: [],
        }}
      />,
    );
    expect(screen.getAllByText("83.3%").length).toBeGreaterThan(0);
    expect(screen.getByText("16.7%")).toBeInTheDocument();
    expect(screen.getByText(/not calibrated/i)).toBeInTheDocument();
  });
});

describe("RiskGauge", () => {
  it("labels score and category accessibly", () => {
    render(<RiskGauge score={72} category="High" />);
    expect(screen.getByLabelText(/score 72 out of 100, category High/i)).toBeInTheDocument();
  });
});

describe("ResultPanel", () => {
  const result: AnalysisResult = {
    analysis_type: "message", risk_score: 64, risk_category: "High", score_type: "heuristic_risk_indicator", calibrated_probability: null,
    summary: "2 indicator(s) matched.", recommendations: ["Do not reply."],
    findings: [{ id: "urgency", title: "Urgency or time pressure", severity: "low", weight: 0.22, explanation: "Scammers rush you.", evidence: ["act now"] }],
    components: [{ name: "ml_model", label: "TF-IDF + Logistic Regression", status: "unavailable", score: null, weight_in_final: 0, note: "Model files not found." }],
  };
  it("explains findings, shows unavailable model, offers PDF and never claims safety", () => {
    render(<MemoryRouter><ResultPanel result={result} caseId={5} /></MemoryRouter>);
    expect(screen.getByText("Urgency or time pressure")).toBeInTheDocument();
    expect(screen.getByText("Scammers rush you.")).toBeInTheDocument();
    expect(screen.getByText("Unavailable")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /download pdf/i })).toHaveAttribute("href", expect.stringContaining("/api/reports/5/pdf"));
    expect(screen.getByText(/not a calibrated probability/i)).toBeInTheDocument();
  });
});

describe("screenshot validation", () => {
  it("rejects wrong types, empty and oversized files", () => {
    expect(validateFile(new File(["x"], "a.txt", { type: "text/plain" }))).toMatch(/PNG, JPG or WEBP/);
    expect(validateFile(new File([], "a.png", { type: "image/png" }))).toMatch(/empty/);
    const big = new File([new Uint8Array(5 * 1024 * 1024 + 1)], "a.png", { type: "image/png" });
    expect(validateFile(big)).toMatch(/5 MB/);
    expect(validateFile(new File(["x"], "a.png", { type: "image/png" }))).toBeNull();
  });
});
