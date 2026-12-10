import { motion } from "framer-motion";
import { CalendarClock, Check } from "lucide-react";
import GlassCard from "../components/GlassCard.jsx";
import { container, item } from "../components/motion.js";

export default function ComingSoon({ entry }) {
  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-6">
        <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">{entry.label}</h1>
        <p className="mt-1.5 text-sm text-muted">{entry.blurb}</p>
      </motion.div>

      <GlassCard className="max-w-2xl p-7">
        <div className="flex items-center gap-4">
          <span className="icon-orb tone-accent">
            <entry.icon size={22} />
          </span>
          <div>
            <p className="text-sm font-bold">Planned for Phase {entry.phase}</p>
            <p className="mt-0.5 flex items-center gap-1.5 text-xs text-muted">
              <CalendarClock size={13} />
              {entry.when}
            </p>
          </div>
        </div>

        <p className="mt-6 text-sm font-semibold text-muted">What will be here</p>
        <ul className="mt-3 space-y-2.5">
          {entry.features.map((feature) => (
            <li key={feature} className="well flex items-center gap-3 px-4 py-3 text-sm">
              <span className="icon-orb tone-ok !h-7 !w-7 !rounded-lg">
                <Check size={14} strokeWidth={3} />
              </span>
              {feature}
            </li>
          ))}
        </ul>
      </GlassCard>
    </motion.div>
  );
}
