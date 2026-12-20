import type { AnalysisResponse, CaseDetail, HistoryPage, ImageTextResponse, MetricsResponse } from "../types/api";

export const API_BASE: string = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, "") || "http://127.0.0.1:8000";

export const endpoints = {
  health: "/health",
  analyzeMessage: "/api/analyze/message",
  analyzeUrl: "/api/analyze/url",
  analyzeImage: "/api/analyze/image",
  history: "/api/history",
  historyItem: (id: number) => `/api/history/${id}`,
  metrics: "/api/metrics",
  reportPdf: (id: number) => `/api/reports/${id}/pdf`,
} as const;

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, init);
  } catch {
    throw new ApiError("Cannot reach the ScamShield backend. Check that it is running on " + API_BASE + ".", 0);
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status}).`;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") detail = body.detail;
    } catch {
      /* keep default message */
    }
    throw new ApiError(detail, res.status);
  }
  return (await res.json()) as T;
}

const json = (body: unknown): RequestInit => ({
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export const api = {
  analyzeMessage: (text: string, source: "text" | "screenshot" = "text") =>
    request<AnalysisResponse>(endpoints.analyzeMessage, json({ text, source })),
  analyzeUrl: (url: string) => request<AnalysisResponse>(endpoints.analyzeUrl, json({ url })),
  analyzeImage: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return request<ImageTextResponse>(endpoints.analyzeImage, { method: "POST", body: form });
  },
  history: (params: { q?: string; type?: string; category?: string; limit?: number; offset?: number }) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => v !== undefined && v !== "" && qs.set(k, String(v)));
    return request<HistoryPage>(`${endpoints.history}?${qs.toString()}`);
  },
  historyItem: (id: number) => request<CaseDetail>(endpoints.historyItem(id)),
  metrics: () => request<MetricsResponse>(endpoints.metrics),
  reportUrl: (id: number) => `${API_BASE}${endpoints.reportPdf(id)}`,
};
