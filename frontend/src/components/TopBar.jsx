import { LogOut, Settings, ShieldCheck } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { useAuth } from "../lib/auth.jsx";
import { useApiStatus } from "../lib/hooks.js";
import { navItems } from "../nav.js";
import Avatar from "./Avatar.jsx";
import PatientSwitcher from "./PatientSwitcher.jsx";

const STATUS_LABELS = {
  online: "Local engine online",
  offline: "Engine not reachable",
  checking: "Checking engine",
};

function AccountMenu({ user, logout }) {
  const [open, setOpen] = useState(false);
  const box = useRef(null);

  useEffect(() => {
    if (!open) return undefined;
    const away = (event) => {
      if (box.current && !box.current.contains(event.target)) setOpen(false);
    };
    const escape = (event) => event.key === "Escape" && setOpen(false);
    document.addEventListener("mousedown", away);
    document.addEventListener("keydown", escape);
    return () => {
      document.removeEventListener("mousedown", away);
      document.removeEventListener("keydown", escape);
    };
  }, [open]);

  return (
    <div ref={box} className="relative flex flex-col items-center" style={{ marginTop: 0 }}>
      <button
        type="button"
        onClick={() => setOpen((value) => !value)}
        aria-haspopup="menu"
        aria-expanded={open}
        aria-label="Account menu"
        className="cursor-pointer rounded-full"
      >
        <Avatar user={user} size={44} />
      </button>
      <span data-notranslate className="mt-1.5 max-w-[11rem] truncate text-center text-[11px] font-bold text-muted">
        {user.name}
      </span>
      {open && (
        <div role="menu" className="glass-card absolute right-0 top-[3.4rem] z-40 w-44 p-1.5">
          <Link
            to="/settings"
            role="menuitem"
            onClick={() => setOpen(false)}
            className="flex items-center gap-2.5 rounded-xl px-3 py-2.5 text-sm font-semibold hover:bg-[var(--track)]"
          >
            <Settings size={16} aria-hidden="true" />
            Profile
          </Link>
          <button
            type="button"
            role="menuitem"
            onClick={() => {
              setOpen(false);
              logout();
            }}
            className="flex w-full cursor-pointer items-center gap-2.5 rounded-xl px-3 py-2.5 text-left text-sm font-semibold hover:bg-[var(--track)]"
          >
            <LogOut size={16} aria-hidden="true" />
            Sign out
          </button>
        </div>
      )}
    </div>
  );
}

export default function TopBar() {
  const status = useApiStatus();
  const { user, logout } = useAuth();
  const { pathname } = useLocation();
  const current = navItems.find((entry) => entry.path === pathname) ?? navItems[0];

  return (
    <header className="mb-6 flex flex-wrap items-start justify-between gap-3">
      <div className="flex items-center gap-3 pt-2.5">
        <span className="brand-mark !h-10 !w-10 !rounded-xl lg:hidden">
          <ShieldCheck size={20} strokeWidth={2.4} />
        </span>
        <p className="text-sm text-muted">
          <span className="hidden font-semibold sm:inline">MEDILENS</span>
          <span className="mx-2 hidden opacity-50 sm:inline">/</span>
          <span className="font-bold text-ink">{current.label}</span>
        </p>
      </div>
      <div className="flex items-start gap-3">
        <span className="glass-chip hidden items-center gap-2 px-3.5 py-2 text-xs font-semibold text-muted sm:inline-flex" style={{ marginTop: 4 }}>
          <span className={`status-dot status-${status}`} />
          {STATUS_LABELS[status]}
        </span>
        <div style={{ marginTop: 4 }}>
          <PatientSwitcher />
        </div>
        {user && <AccountMenu user={user} logout={logout} />}
      </div>
    </header>
  );
}
