import { afterEach, describe, expect, it, vi } from "vitest";
import { API_BASE, api, endpoints } from "./api";

afterEach(() => vi.restoreAllMocks());

function mockFetch(body: unknown, status = 200) {
  const fn = vi.fn().mockResolvedValue({ ok: status < 400, status, json: async () => body });
  vi.stubGlobal("fetch", fn);
  return fn;
}

describe("API client uses the backend's real endpoints", () => {
  it("has the exact paths implemented by FastAPI", () => {
    expect(endpoints.health).toBe("/health");
    expect(endpoints.analyzeMessage).toBe("/api/analyze/message");
    expect(endpoints.analyzeUrl).toBe("/api/analyze/url");
    expect(endpoints.analyzeImage).toBe("/api/analyze/image");
    expect(endpoints.history).toBe("/api/history");
    expect(endpoints.historyItem(7)).toBe("/api/history/7");
    expect(endpoints.metrics).toBe("/api/metrics");
    expect(endpoints.reportPdf(7)).toBe("/api/reports/7/pdf");
  });

  it("posts message text as JSON to /api/analyze/message", async () => {
    const f = mockFetch({ case_id: 1, result: {}, saved: true, warning: null });
    await api.analyzeMessage("hello", "screenshot");
    const [url, init] = f.mock.calls[0];
    expect(url).toBe(`${API_BASE}/api/analyze/message`);
    expect(init.method).toBe("POST");
    expect(JSON.parse(init.body)).toEqual({ text: "hello", source: "screenshot" });
  });

  it("posts the URL to /api/analyze/url", async () => {
    const f = mockFetch({});
    await api.analyzeUrl("http://x.com");
    expect(f.mock.calls[0][0]).toBe(`${API_BASE}/api/analyze/url`);
    expect(JSON.parse(f.mock.calls[0][1].body)).toEqual({ url: "http://x.com" });
  });

  it("uploads screenshots as multipart form data without a manual content-type", async () => {
    const f = mockFetch({ ocr_available: false, text: "", language: "", warning: "x", notice: "" });
    await api.analyzeImage(new File([new Uint8Array([1, 2])], "a.png", { type: "image/png" }));
    const init = f.mock.calls[0][1];
    expect(f.mock.calls[0][0]).toBe(`${API_BASE}/api/analyze/image`);
    expect(init.body).toBeInstanceOf(FormData);
    expect(init.headers).toBeUndefined();
  });

  it("builds history queries, skipping empty filters", async () => {
    const f = mockFetch({ total: 0, items: [], limit: 10, offset: 0 });
    await api.history({ q: "otp", type: "", category: "High", limit: 10, offset: 0 });
    expect(f.mock.calls[0][0]).toBe(`${API_BASE}/api/history?q=otp&category=High&limit=10&offset=0`);
  });

  it("surfaces server error detail and network failures", async () => {
    mockFetch({ detail: "Message text is empty." }, 422);
    await expect(api.analyzeMessage(" ")).rejects.toThrow("Message text is empty.");
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("fail")));
    await expect(api.metrics()).rejects.toThrow(/Cannot reach the ScamShield backend/);
  });

  it("links reports to the PDF endpoint", () => {
    expect(api.reportUrl(3)).toBe(`${API_BASE}/api/reports/3/pdf`);
  });
});
