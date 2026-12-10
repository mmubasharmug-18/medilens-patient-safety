import { motion } from "framer-motion";
import { Layers, Moon, Sparkles } from "lucide-react";
import { THEMES, useTheme } from "../lib/theme.jsx";
import { spring } from "./motion.js";

const ICONS = { dark: Moon, light: Sparkles, soft: Layers };

export default function ThemeSwitcher() {
  const { theme, setTheme } = useTheme();

  return (
    <div role="radiogroup" aria-label="Theme" className="glass-chip flex items-center gap-1 p-1">
      {THEMES.map((option) => {
        const Icon = ICONS[option.id];
        const active = theme === option.id;
        return (
          <button
            key={option.id}
            type="button"
            role="radio"
            aria-checked={active}
            title={option.label}
            onClick={() => setTheme(option.id)}
            className="relative flex h-9 cursor-pointer items-center rounded-full px-3 text-xs font-bold"
          >
            {active && (
              <motion.span layoutId="theme-pill" className="theme-pill absolute inset-0 rounded-full" transition={spring} />
            )}
            <span className={`relative z-10 flex items-center gap-2 ${active ? "text-btn-ink" : "text-muted"}`}>
              <Icon size={16} strokeWidth={2.2} />
              <span className="hidden md:inline">{option.short}</span>
            </span>
          </button>
        );
      })}
    </div>
  );
}
