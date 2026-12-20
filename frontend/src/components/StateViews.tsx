import type { ReactNode } from "react";

export function Loading({ label = "Loading" }: { label?: string }) {
  return (
    <div role="status" className="flex items-center gap-3 p-6 text-dim">
      <span className="h-4 w-4 animate-spin rounded-full border-2 border-line border-t-cyan" aria-hidden="true" />
      {label}…
    </div>
  );
}

export function ErrorBox({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div role="alert" className="rounded-xl border border-danger/50 bg-danger/10 p-4 text-sm">
      <p className="m-0 font-medium text-danger">Something needs attention</p>
      <p className="mt-1 mb-0 text-mist/90">{message}</p>
      {onRetry && (
        <button className="btn-ghost mt-3" onClick={onRetry}>
          Try again
        </button>
      )}
    </div>
  );
}

export function Empty({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="rounded-xl border border-dashed border-line p-8 text-center">
      <p className="m-0 font-display text-lg">{title}</p>
      {children && <div className="mt-2 text-sm text-dim">{children}</div>}
    </div>
  );
}

export function Notice({ tone = "info", children }: { tone?: "info" | "warn" | "ok"; children: ReactNode }) {
  const cls = tone === "warn" ? "border-warn/50 bg-warn/10" : tone === "ok" ? "border-ok/50 bg-ok/10" : "border-blue/40 bg-blue/10";
  return <div className={`rounded-xl border p-3 text-sm ${cls}`}>{children}</div>;
}
