
import { useState } from "react";
import ResultPanel from "../components/ResultPanel";
import { ErrorBox } from "../components/StateViews";
import { api } from "../services/api";
import type { AnalysisResponse } from "../types/api";

export const MESSAGE_LIMIT = 5000;

const EXAMPLES: { label: string; text: string }[] = [
  {
    label: "Bank KYC threat",
    text: "URGENT: Your SBI account will be blocked today. Update your KYC now at http://sbi-kyc-update.top/login or lose access.",
  },
  {
    label: "Prize and fee",
    text: "Congratulations! You have won Rs 25,00,000 in the lucky draw. Claim your prize by paying a processing fee of Rs 4,999.",
  },
  {
    label: "Tamil-English OTP",
    text: "Ungal OTP-ya udane anuppunga, illana ungal bank account close aagidum.",
  },
  {
    label: "Genuine OTP notice",
    text: "Your OTP for login is 482913. It is valid for 10 minutes. Do not share this OTP with anyone, including bank staff.",
  },
  {
    label: "Delivery update",
    text: "Hi, your Swiggy order #48213 is out for delivery and will arrive in about 15 minutes.",
  },
];

export default function MessagePage() {
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [res, setRes] = useState<AnalysisResponse | null>(null);

  async function run() {
    if (!text.trim() || loading) return;

    setLoading(true);
    setError(null);
    setRes(null);

    try {
      setRes(await api.analyzeMessage(text));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Analysis failed.");
    } finally {
      setLoading(false);
    }
  }

  function chooseExample(example: string) {
    setText(example);
    setRes(null);
    setError(null);
  }

  function clearMessage() {
    setText("");
    setRes(null);
    setError(null);
  }

  const empty = text.trim().length === 0;
  const nearLimit = text.length >= MESSAGE_LIMIT * 0.9;

  return (
    <div className="arrive space-y-6">
      {/* Page heading */}
      <header>
        <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-cyan">
          Threat detection / Text analysis
        </p>

        <h1 className="m-0 font-display text-3xl font-semibold md:text-4xl">
          Message analyzer
        </h1>

        <p className="mb-0 mt-3 max-w-[65ch] text-sm leading-relaxed text-dim">
          Examine suspicious SMS messages, WhatsApp conversations and emails.
          ScamShield AI checks for suspicious language, urgency, financial
          requests and other potential warning signs.
        </p>
      </header>

      {/* Input panel */}
      <section className="panel p-4 md:p-6" aria-label="Message analysis form">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="m-0 text-lg font-semibold">Inspect a message</h2>
            <p className="mb-0 mt-1 text-xs text-dim">
              Paste or type the message you want to examine.
            </p>
          </div>

          <span className="rounded-full border border-line bg-deep px-3 py-1 text-xs text-cyan">
            English · Tamil-English
          </span>
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            void run();
          }}
        >
          <label
            htmlFor="msg"
            className="mb-2 block text-sm font-medium text-mist"
          >
            Message content
          </label>

          <textarea
            id="msg"
            className="field min-h-[190px] resize-y leading-relaxed"
            maxLength={MESSAGE_LIMIT}
            value={text}
            onChange={(e) => {
              setText(e.target.value);
              setRes(null);
              setError(null);
            }}
            placeholder="Paste a suspicious SMS, WhatsApp message or email here..."
            aria-describedby="message-counter"
          />

          <div className="mt-2 flex flex-wrap items-center justify-between gap-2">
            <p
              id="message-counter"
              className={`m-0 text-xs ${
                nearLimit ? "text-warn" : "text-dim"
              }`}
              aria-live="polite"
            >
              {text.length.toLocaleString()} / {MESSAGE_LIMIT.toLocaleString()} characters
              {nearLimit && " · Approaching limit"}
            </p>

            {text.length > 0 && (
              <button
                type="button"
                className="text-xs text-dim underline decoration-line underline-offset-4 hover:text-mist"
                onClick={clearMessage}
              >
                Clear message
              </button>
            )}
          </div>

          <div className="mt-5 flex flex-wrap items-center gap-3">
            <button
              type="submit"
              className="btn-primary min-w-[170px]"
              disabled={empty || loading}
            >
              {loading ? "Analysing..." : "Analyse message →"}
            </button>

            <span className="text-xs text-dim">
              {loading ? "Please wait while the analysis runs." : "Analysis runs through your backend."}
            </span>
          </div>
        </form>

        {/* Example messages */}
        <div className="mt-6 border-t border-line pt-5">
          <p className="mb-3 text-xs font-semibold uppercase tracking-wider text-dim">
            Try a sample message
          </p>

          <div className="flex flex-wrap gap-2">
            {EXAMPLES.map((example) => (
              <button
                key={example.label}
                type="button"
                className="chip"
                onClick={() => chooseExample(example.text)}
                aria-label={`Load example: ${example.label}`}
              >
                {example.label}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Privacy information */}
      <section className="flex gap-3 rounded-xl border border-line bg-deep/50 p-4">
        <span className="mt-0.5 text-lg text-cyan" aria-hidden="true">
          ◈
        </span>

        <div>
          <h2 className="m-0 text-sm font-semibold">
            Privacy and safe analysis
          </h2>
          <p className="mb-0 mt-1 text-xs leading-relaxed text-dim">
            Messages are submitted to your configured ScamShield backend.
            URLs in messages are analysed as text and are not opened by the
            application. Avoid pasting real passwords, OTPs or sensitive
            personal information.
          </p>
        </div>
      </section>

      {/* Error and result */}
      {error && (
        <div role="alert">
          <ErrorBox message={error} />
        </div>
      )}

      {res && (
        <ResultPanel
          result={res.result}
          caseId={res.case_id}
          saved={res.saved}
          warning={res.warning}
        />
      )}
    </div>
  );
}
