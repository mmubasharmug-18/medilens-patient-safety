import { motion } from "framer-motion";
import { ShieldCheck, WifiOff } from "lucide-react";
import { NavLink } from "react-router-dom";
import { useAuth } from "../lib/auth.jsx";
import { translate, useLanguage } from "../lib/language.jsx";
import { visibleNav } from "../nav.js";
import { spring } from "./motion.js";

const SHORT_RO = { Reminders: "Yaad" };

function navLabel(short, lang) {
  if (lang === "ro" && SHORT_RO[short]) return SHORT_RO[short];
  return translate(short, lang) ?? short;
}

export default function Sidebar() {
  const { user } = useAuth();
  const { lang } = useLanguage();
  return (
    <aside className="nav-surface sticky top-6 z-20 hidden h-[calc(100vh-3rem)] w-[96px] shrink-0 flex-col items-center self-start px-2 py-5 lg:flex">
      <span className="brand-mark" title="MEDILENS">
        <ShieldCheck size={22} strokeWidth={2.4} />
      </span>

      <nav aria-label="Main" className="mt-6 flex min-h-0 flex-1 flex-col items-center gap-1 overflow-y-auto overflow-x-hidden">
        {visibleNav(user).map((entry) => (
          <NavLink
            key={entry.path}
            to={entry.path}
            end={entry.path === "/"}
            aria-label={entry.label}
            className="group relative block w-full rounded-2xl"
          >
            {({ isActive }) => (
              <>
                {isActive && (
                  <motion.span layoutId="sidebar-active" className="nav-active absolute inset-0 rounded-2xl" transition={spring} />
                )}
                <span
                  className={`relative z-10 flex flex-col items-center gap-1 px-1 py-1.5 transition-colors ${
                    isActive ? "text-nav-active-ink" : "text-nav-muted group-hover:text-nav-ink"
                  }`}
                >
                  <entry.icon size={21} strokeWidth={2.1} />
                  <span data-notranslate className="whitespace-nowrap text-[10.5px] font-bold leading-tight">{navLabel(entry.short, lang)}</span>
                </span>
                <span
                  role="tooltip"
                  className="pointer-events-none absolute left-full top-1/2 z-50 ml-4 -translate-y-1/2 whitespace-nowrap rounded-xl bg-black/85 px-3 py-1.5 text-xs font-semibold text-white opacity-0 shadow-lg transition-opacity duration-150 group-hover:opacity-100 group-focus-visible:opacity-100"
                >
                  {entry.label}
                </span>
              </>
            )}
          </NavLink>
        ))}
      </nav>

      <span className="nav-note flex flex-col items-center gap-1 py-1" title="Runs fully offline. No cloud service is used.">
        <WifiOff size={18} className="text-nav-muted" />
        <span className="text-[10px] font-bold leading-tight text-nav-muted">Offline</span>
      </span>
    </aside>
  );
}
