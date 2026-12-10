import { motion } from "framer-motion";
import AnimatedNumber from "./AnimatedNumber.jsx";

const TONES = { low: "ok", moderate: "warn", high: "danger" };
const WORDS = { low: "Low", moderate: "Moderate", high: "High" };

export default function OrganBar({ organ, compact = false }) {
  const tone = TONES[organ.level];
  return (
    <div className={`tone-${tone}`}>
      <div className="mb-2 flex items-baseline justify-between gap-3">
        <span className="text-sm font-bold">{organ.label}</span>
        <span className="text-sm font-extrabold">
          <AnimatedNumber value={organ.percent} />%
          <span className="ml-2 text-xs font-semibold text-muted">{WORDS[organ.level]}</span>
        </span>
      </div>
      <div
        className="h-4 w-full overflow-hidden rounded-full"
        style={{ background: "var(--track)" }}
        role="meter"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={organ.percent}
        aria-label={`${organ.label} load`}
      >
        <motion.div
          className="h-full rounded-full"
          initial={{ width: 0 }}
          animate={{ width: `${Math.max(3, organ.percent)}%` }}
          transition={{ type: "spring", stiffness: 70, damping: 16 }}
          style={{ background: "var(--tone)" }}
        />
      </div>
    </div>
  );
}
