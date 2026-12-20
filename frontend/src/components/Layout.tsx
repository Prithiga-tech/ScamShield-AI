import { NavLink, Outlet } from "react-router-dom";

const NAV = [
  { to: "/", label: "Overview", end: true },
  { to: "/message", label: "Message analyzer" },
  { to: "/url", label: "URL analyzer" },
  { to: "/screenshot", label: "Screenshot" },
  { to: "/cases", label: "Case history" },
  { to: "/privacy", label: "Privacy & limits" },
];

function Logo() {
  return (
    <div className="flex items-center gap-3">
      <svg width="34" height="34" viewBox="0 0 32 32" aria-hidden="true">
        <path d="M16 3l11 4.3v8.4c0 6.3-4.5 11.2-11 13.3C9.5 26.900 5 22 5 15.700V7.300z" fill="#0f1d44" stroke="#3de0ff" strokeWidth="1.6" />
        <path d="M11 16l3.600 3.600 6.800-7.200" fill="none" stroke="#a184ff" strokeWidth="2.400" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      <span className="font-display text-xl font-semibold tracking-tight">
        ScamShield <span className="text-cyan">AI</span>
      </span>
    </div>
  );
}

export default function Layout() {
  const link = ({ isActive }: { isActive: boolean }) =>
    `block whitespace-nowrap rounded-lg px-3 py-2 text-sm no-underline transition-colors ${
      isActive ? "bg-blue/20 text-mist ring-1 ring-blue/50" : "text-dim hover:bg-raise hover:text-mist"
    }`;
  return (
    <div className="min-h-screen lg:grid lg:grid-cols-[250px_1fr]">
      <aside className="border-b border-line bg-deep/80 p-4 lg:sticky lg:top-0 lg:h-screen lg:border-r lg:border-b-0 lg:p-5">
        <Logo />
        <nav aria-label="Main" className="mt-4 flex gap-1 overflow-x-auto lg:mt-8 lg:flex-col">
          {NAV.map((n) => (
            <NavLink key={n.to} to={n.to} end={n.end} className={link}>
              {n.label}
            </NavLink>
          ))}
        </nav>
        <p className="mt-8 hidden text-xs leading-relaxed text-dim lg:block">
          Defensive decision support. Links are analysed as text and are never opened.
        </p>
      </aside>
      <main className="mx-auto w-full max-w-[1100px] p-4 md:p-8">
        <Outlet />
      </main>
    </div>
  );
}
