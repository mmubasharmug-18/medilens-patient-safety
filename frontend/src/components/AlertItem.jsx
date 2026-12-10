import { motion } from "framer-motion";
import { item } from "./motion.js";
import SeverityBadge from "./SeverityBadge.jsx";

const KIND_LABELS = {
  interaction: "Drug interaction",
  duplicate: "Duplicate medicine",
  profile: "Patient profile",
  lab: "Lab result",
};

export default function AlertItem({ alert }) {
  return (
    <motion.li variants={item} className={`alert-row sev-${alert.severity}`}>
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
        <SeverityBadge level={alert.severity} />
        <h3 className="text-base font-bold">{alert.medicines.join(" + ")}</h3>
      </div>
      <p className="mt-0.5 text-xs text-muted">{alert.salts.join(" + ")}</p>
      <p className="mt-3 text-sm leading-relaxed">{alert.effect}</p>
      <p className="mt-1.5 text-sm leading-relaxed text-muted">
        <span className="font-semibold text-ink">What to do: </span>
        {alert.advice}
      </p>
      <div className="mt-3 flex flex-wrap items-center gap-2">
        {alert.kind && <span className="chip">{KIND_LABELS[alert.kind]}</span>}
        {alert.context && <span className="chip">{alert.context}</span>}
        <span className="chip">Confidence: {alert.confidence}</span>
        {alert.organs.map((organ) => (
          <span key={organ} className="chip capitalize">
            {organ}
          </span>
        ))}
      </div>
    </motion.li>
  );
}
