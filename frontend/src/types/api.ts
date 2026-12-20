export type RiskCategory = "Low indicators" | "Moderate" | "High" | "Critical";

export interface Finding {
  id: string;
  title: string;
  severity: "info" | "low" | "medium" | "high";
  weight: number;
  explanation: string;
  evidence?: string[] | string;
}

export interface ScoreComponent {
  name: string;
  label: string;
  status: string;
  score: number | null;
  weight_in_final: number;
  note?: string | null;
  top_terms?: { term: string; contribution: number }[];
}

export interface CheckInfo {
  performed: boolean;
  status?: string;
  note?: string;
}

export interface AnalysisResult {
  analysis_type: "message" | "url";
  risk_score: number;
  risk_category: RiskCategory;
  score_type: string;
  calibrated_probability: null;
  summary: string;
  findings: Finding[];
  recommendations: string[];
  components?: ScoreComponent[];
  links?: { url: string; risk_score: number; risk_category: string }[];
  checks?: Record<string, CheckInfo>;
  language_hint?: string;
  normalized_url?: string;
  host?: string;
  registered_domain?: string;
  input?: string;
}

export interface AnalysisResponse {
  case_id: number | null;
  result: AnalysisResult;
  saved: boolean;
  warning: string | null;
}

export interface ImageTextResponse {
  ocr_available: boolean;
  text: string;
  language: string;
  warning: string | null;
  notice: string;
}

export interface CaseSummary {
  id: number;
  analysis_type: "message" | "url";
  source: string;
  created_at: string;
  risk_score: number;
  risk_category: RiskCategory;
  summary: string;
  input_excerpt: string;
  top_findings: string[];
}

export interface CaseDetail extends CaseSummary {
  result: AnalysisResult;
}

export interface HistoryPage {
  total: number;
  limit: number;
  offset: number;
  items: CaseSummary[];
}

export interface ModelMetrics {
  n_samples: number;
  accuracy: number;
  precision: number;
  recall: number;
  f1: number;
  false_positive_rate: number | null;
  confusion_matrix: { tn: number; fp: number; fn: number; tp: number };
  roc_auc?: number;
  brier_score?: number;
}

export type Evaluation =
  | { status: "not_evaluated" }
  | {
      status: "evaluated";
      trained_at: string;
      serving_model: string;
      dataset: { n_total: number; n_train: number; n_test: number; provenance: string };
      test_metrics: ModelMetrics;
      calibration: { validated: boolean; note: string };
      limitations: string[];
    };

export interface MetricsResponse {
  total_analyses: number;
  suspicious_detections: number;
  risk_distribution: { category: RiskCategory; count: number }[];
  activity: { date: string; total: number; suspicious: number }[];
  recent: { id: number; analysis_type: string; risk_score: number; risk_category: RiskCategory; created_at: string; summary: string }[];
  model: { available: boolean; error: string | null; evaluation: Evaluation };
  ocr: { available: boolean; reason: string | null; languages: string[] };
  external_reputation: { configured: boolean };
}
