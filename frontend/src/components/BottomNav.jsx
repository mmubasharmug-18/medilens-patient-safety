import { motion } from "framer-motion";
import { NavLink } from "react-router-dom";
import { useAuth } from "../lib/auth.jsx";
import { visibleNav } from "../nav.js";
import { spring } from "./motion.js";

export default function BottomNav() {
  const { user } = useAuth();
  if (!user) return null;
  return (
    <nav
      aria-label="Main"
      className="nav-surface fixed inset-x-4 bottom-4 z-30 mx-auto flex max-w-lg items-center justify-between gap-1 rounded-full p-1.5 lg:hidden"
    >
      {visibleNav(user).map((entry) => (
        <NavLink
          key={entry.path}
          to={entry.path}
          end={entry.path === "/"}
          aria-label={entry.label}
          title={entry.label}
          className="relative grid h-11 min-w-0 flex-1 place-items-center rounded-full"
        >
          {({ isActive }) => (
            <>
              {isActive && (
                <motion.span layoutId="bottom-active" className="nav-active absolute inset-0 rounded-full" transition={spring} />
              )}
              <entry.icon
                size={20}
                strokeWidth={2.1}
                className={`relative z-10 ${isActive ? "text-nav-active-ink" : "text-nav-muted"}`}
              />
            </>
          )}
        </NavLink>
      ))}
    </nav>
  );
}
