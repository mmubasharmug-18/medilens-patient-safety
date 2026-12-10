import { motion } from "framer-motion";

const TONES = { normal: "ok", high: "danger", low: "warn" };

export default function LabGauge({ gauge, status }) {
  const tone = TONES[status];
  const marker = Math.min(0.97, Math.max(0.03, gauge.marker));
  return (
    <div className={`relative h-3 w-full rounded-full tone-${tone}`} style={{ background: "var(--track)" }} aria-hidden="true">
      <div
        className="absolute inset-y-0 rounded-full"
        style={{
          left: `${gauge.zone_start * 100}%`,
          width: `${(gauge.zone_end - gauge.zone_start) * 100}%`,
          background: "color-mix(in srgb, var(--ok) 45%, transparent)",
        }}
      />
      <motion.span
        initial={{ left: "50%", opacity: 0 }}
        animate={{ left: `${marker * 100}%`, opacity: 1 }}
        transition={{ type: "spring", stiffness: 120, damping: 18, delay: 0.2 }}
        className="absolute top-1/2 h-5 w-5 -translate-x-1/2 -translate-y-1/2 rounded-full border-2"
        style={{ background: "var(--tone)", borderColor: "var(--card-bg)" }}
      />
    </div>
  );
}
