import { motion } from "framer-motion";
import AnimatedNumber from "./AnimatedNumber.jsx";

const LEVELS = [
  { key: "major", label: "Major", color: "var(--danger)" },
  { key: "moderate", label: "Moderate", color: "var(--warn)" },
  { key: "minor", label: "Minor", color: "var(--ok)" },
];

export default function SeverityDonut({ counts, size = 176 }) {
  const stroke = 18;
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const center = size / 2;
  const total = LEVELS.reduce((sum, level) => sum + counts[level.key], 0);

  let offset = 0;
  const segments = LEVELS.filter((level) => counts[level.key] > 0).map((level) => {
    const length = (counts[level.key] / total) * circumference;
    const gap = total > 1 ? 7 : 0;
    const dash = Math.max(length - gap, 1);
    const segment = { ...level, dash, offset };
    offset += length;
    return segment;
  });

  return (
    <div>
      <div className="relative mx-auto grid place-items-center" style={{ width: size, height: size }}>
        <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} className="-rotate-90" aria-hidden="true">
          <circle cx={center} cy={center} r={radius} fill="none" stroke="var(--track)" strokeWidth={stroke} />
          {total === 0 && (
            <circle cx={center} cy={center} r={radius} fill="none" stroke="var(--ok)" strokeWidth={stroke} opacity="0.7" />
          )}
          {segments.map((segment, index) => (
            <motion.circle
              key={segment.key}
              cx={center}
              cy={center}
              r={radius}
              fill="none"
              stroke={segment.color}
              strokeWidth={stroke}
              strokeLinecap="round"
              strokeDashoffset={-segment.offset}
              initial={{ strokeDasharray: `0 ${circumference}` }}
              animate={{ strokeDasharray: `${segment.dash} ${circumference - segment.dash}` }}
              transition={{ duration: 1, delay: 0.25 + index * 0.15, ease: [0.22, 1, 0.36, 1] }}
            />
          ))}
        </svg>
        <div className="absolute text-center">
          <div className="text-4xl font-extrabold leading-none">
            <AnimatedNumber value={total} />
          </div>
          <div className="mt-1 text-xs font-medium text-muted">{total === 1 ? "alert" : "alerts"}</div>
        </div>
      </div>
      <ul className="mt-5 space-y-2">
        {LEVELS.map((level) => (
          <li key={level.key} className="flex items-center justify-between text-sm">
            <span className="flex items-center gap-2 font-medium text-muted">
              <span
                className="h-2.5 w-2.5 rounded-full"
                style={{ background: level.color }}
              />
              {level.label}
            </span>
            <span className="font-bold">{counts[level.key]}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
