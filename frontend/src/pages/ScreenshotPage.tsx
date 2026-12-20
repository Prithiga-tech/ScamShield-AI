import { useState } from "react";
import ResultPanel from "../components/ResultPanel";
import { ErrorBox, Notice } from "../components/StateViews";
import { api } from "../services/api";
import type { AnalysisResponse, ImageTextResponse } from "../types/api";

export const MAX_BYTES = 5 * 1024 * 1024;
export const ALLOWED = ["image/png", "image/jpeg", "image/webp"];

export function validateFile(f: File): string | null {
  if (!ALLOWED.includes(f.type)) return "Choose a PNG, JPG or WEBP screenshot.";
  if (f.size > MAX_BYTES) return "That file is larger than 5 MB. Crop or compress it and try again.";
  if (f.size === 0) return "That file is empty.";
  return null;
}

export default function ScreenshotPage() {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [ocr, setOcr] = useState<ImageTextResponse | null>(null);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState<"ocr" | "analyse" | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [res, setRes] = useState<AnalysisResponse | null>(null);

  function pick(f: File | undefined) {
    setError(null); setRes(null); setOcr(null); setText("");
    if (preview) URL.revokeObjectURL(preview);
    if (!f) { setFile(null); setPreview(null); return; }
    const problem = validateFile(f);
    if (problem) { setFile(null); setPreview(null); setError(problem); return; }
    setFile(f);
    setPreview(URL.createObjectURL(f));
  }

  async function extract() {
    if (!file) return;
    setBusy("ocr"); setError(null);
    try {
      const r = await api.analyzeImage(file);
      setOcr(r); setText(r.text);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Upload failed.");
    } finally { setBusy(null); }
  }

  async function analyse() {
    setBusy("analyse"); setError(null);
    try { setRes(await api.analyzeMessage(text, "screenshot")); }
    catch (e) { setRes(null); setError(e instanceof Error ? e.message : "Analysis failed."); }
    finally { setBusy(null); }
  }

  return (
    <div className="arrive">
      <h1 className="m-0 text-4xl">Screenshot analyzer</h1>
      <p className="mt-2 mb-6 max-w-[62ch] text-dim">
        Upload a screenshot of a suspicious chat or SMS. Text is read with OCR, then you review and correct it before anything is scored. Text inside an image is treated as data, never as instructions.
      </p>
      <div className="panel p-5">
        <label htmlFor="shot" className="mb-2 block text-sm font-medium">Screenshot (PNG, JPG or WEBP, up to 5 MB)</label>
        <input id="shot" type="file" accept=".png,.jpg,.jpeg,.webp,image/png,image/jpeg,image/webp" className="field" onChange={(e) => pick(e.target.files?.[0])} />
        {preview && <img src={preview} alt="Selected screenshot preview" className="mt-4 max-h-64 rounded-lg border border-line" />}
        <div className="mt-4">
          <button className="btn-primary" disabled={!file || busy !== null} onClick={extract}>
            {busy === "ocr" ? "Reading screenshot…" : "Extract text"}
          </button>
        </div>
      </div>

      {error && <div className="mt-4"><ErrorBox message={error} /></div>}

      {ocr && (
        <div className="panel mt-6 p-5">
          {!ocr.ocr_available && (
            <Notice tone="warn">
              <p className="m-0 font-medium">OCR is not available on this computer.</p>
              <p className="mt-1 mb-0">{ocr.warning} You can still type or paste the text from the screenshot below, then analyse it.</p>
            </Notice>
          )}
          {ocr.ocr_available && ocr.warning && <Notice tone="warn">{ocr.warning}</Notice>}
          <label htmlFor="ocrtext" className="mt-4 mb-2 block text-sm font-medium">Extracted text (review and edit before analysis)</label>
          <textarea id="ocrtext" className="field min-h-[140px]" value={text} maxLength={5000} onChange={(e) => setText(e.target.value)} />
          <p className="mt-2 mb-0 text-xs text-dim">{ocr.notice}</p>
          <div className="mt-4">
            <button className="btn-primary" disabled={!text.trim() || busy !== null} onClick={analyse}>
              {busy === "analyse" ? "Analysing…" : "Analyse reviewed text"}
            </button>
          </div>
        </div>
      )}
      {res && <ResultPanel result={res.result} caseId={res.case_id} saved={res.saved} warning={res.warning} />}
    </div>
  );
}
