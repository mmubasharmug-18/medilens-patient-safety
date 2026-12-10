import { motion } from "framer-motion";
import AnimatedNumber from "./AnimatedNumber.jsx";

function toneFor(value) {
  if (value >= 80) return "ok";
  if (value >= 50) return "warn";
  return "danger";
}

export default function ScoreRing({ value, label, size = 224 }) {
  const stroke = 16;
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const tone = toneFor(value);
  const center = size / 2;
  const roomy = size >= 210;
  const badge = (
    <span className="sev-badge" style={{ "--sev": "var(--tone)" }}>
      <span className="sev-dot" />
      {label}
    </span>
  );

  return (
    <div className={`tone-${tone} flex flex-col items-center`}>
    <div className="relative grid place-items-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} className="-rotate-90 overflow-visible" aria-hidden="true">
        <circle cx={center} cy={center} r={radius} fill="none" stroke="var(--track)" strokeWidth={stroke} />
        <motion.circle
          cx={center}
          cy={center}
          r={radius}
          fill="none"
          stroke="var(--tone)"
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: circumference * (1 - value / 100) }}
          transition={{ duration: 1.4, ease: [0.22, 1, 0.36, 1], delay: 0.2 }}
        />
      </svg>
      <div className="absolute flex flex-col items-center text-center">
        <span className={`${roomy ? "text-6xl" : "text-5xl"} font-extrabold leading-none tracking-tight`}>
          <AnimatedNumber value={value} />
        </span>
        <span className="mt-1 text-sm font-medium text-muted">out of 100</span>
        {roomy && <span className="mt-3">{badge}</span>}
      </div>
    </div>
    {!roomy && <div className="mt-3">{badge}</div>}
    </div>
  );
}
