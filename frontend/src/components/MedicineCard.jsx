import { motion } from "framer-motion";
import { Clock, Layers, Pencil, Trash2 } from "lucide-react";
import { useState } from "react";
import { formatTime } from "../lib/doses.js";
import { FREQUENCIES } from "../lib/frequencies.js";
import { item } from "./motion.js";
import SeverityBadge from "./SeverityBadge.jsx";

function EditForm({ medicine, onSave, onCancel, saving }) {
  const options = FREQUENCIES.some((option) => option.label === medicine.frequency)
    ? FREQUENCIES
    : [{ label: medicine.frequency, times: medicine.times }, ...FREQUENCIES];
  const [dose, setDose] = useState(medicine.dose);
  const [frequency, setFrequency] = useState(medicine.frequency);
  const [times, setTimes] = useState(medicine.times);

  function pick(option) {
    setFrequency(option.label);
    setTimes(option.times);
  }

  return (
    <form
      className="mt-4 space-y-3 border-t border-[var(--line)] pt-4"
      onSubmit={(event) => {
        event.preventDefault();
        onSave({ dose: dose.trim(), frequency, times: times.filter(Boolean) });
      }}
    >
      <div>
        <label htmlFor={`dose-${medicine.id}`} className="text-[13px] font-semibold text-muted">
          Dose
        </label>
        <input
          id={`dose-${medicine.id}`}
          value={dose}
          onChange={(event) => setDose(event.target.value)}
          maxLength={40}
          required
          className="well mt-1.5 w-full bg-transparent px-4 py-2.5 text-sm font-medium text-ink outline-none"
        />
      </div>
      <div>
        <p className="text-[13px] font-semibold text-muted">How often</p>
        <div className="mt-1.5 flex flex-wrap gap-2">
          {options.map((option) => (
            <button
              key={option.label}
              type="button"
              onClick={() => pick(option)}
              aria-pressed={frequency === option.label}
              className={`chip cursor-pointer ${frequency === option.label ? "!border-accent !text-accent" : ""}`}
            >
              {option.label}
            </button>
          ))}
        </div>
      </div>
      {times.length > 0 && (
        <div>
          <p className="text-[13px] font-semibold text-muted">Dose times</p>
          <div className="mt-1.5 flex flex-wrap gap-2">
            {times.map((value, index) => (
              <input
                key={index}
                type="time"
                value={value}
                aria-label={`Dose time ${index + 1}`}
                onChange={(event) => setTimes((current) => current.map((entry, position) => (position === index ? event.target.value : entry)))}
                className="well bg-transparent px-3 py-2 text-sm font-semibold text-ink outline-none"
              />
            ))}
          </div>
        </div>
      )}
      <div className="flex flex-wrap gap-2">
        <button type="submit" disabled={saving || !dose.trim()} className="btn-accent cursor-pointer disabled:opacity-50">
          {saving ? "Saving" : "Save changes"}
        </button>
        <button type="button" onClick={onCancel} className="chip cursor-pointer">
          Cancel
        </button>
      </div>
    </form>
  );
}

export default function MedicineCard({ medicine, onRemove, removing, onSave, saving }) {
  const [confirming, setConfirming] = useState(false);
  const [editing, setEditing] = useState(false);
  const hasDuplicate = medicine.duplicate_with.length > 0;

  return (
    <motion.li variants={item} layout className={`well relative p-5 ${medicine.top_severity ? `sev-${medicine.top_severity}` : ""}`}>
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0">
          <h3 className="text-lg font-extrabold leading-tight">{medicine.brand}</h3>
          <p className="mt-0.5 text-sm text-muted">
            {medicine.strength}, {medicine.form}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {medicine.top_severity ? (
            <span className="flex items-center gap-2">
              <SeverityBadge level={medicine.top_severity} />
              <span className="text-xs font-semibold text-muted">
                {medicine.alert_count} {medicine.alert_count === 1 ? "alert" : "alerts"}
              </span>
            </span>
          ) : (
            <span className="chip text-ok">No alerts</span>
          )}
        </div>
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-2">
        <span className="chip">
          <Layers size={13} />
          Generic: {medicine.salt}
        </span>
        <span className="chip">{medicine.drug_class}</span>
      </div>

      {hasDuplicate && (
        <p className="mt-3 rounded-xl bg-[color-mix(in_srgb,var(--danger)_14%,transparent)] px-3.5 py-2.5 text-sm font-semibold text-danger">
          Same salt as {medicine.duplicate_with.join(", ")}. You may be taking a double dose.
        </p>
      )}

      {medicine.also_sold_as.length > 0 && (
        <p className="mt-3 text-xs leading-relaxed text-muted">
          <span className="font-semibold">Also sold as: </span>
          {medicine.also_sold_as.join(", ")}
        </p>
      )}

      <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-[var(--line)] pt-4">
        <div className="min-w-0 text-sm">
          <p className="font-semibold">
            {medicine.dose}, {medicine.frequency.toLowerCase()}
          </p>
          {medicine.times.length > 0 && (
            <p className="mt-1 flex flex-wrap items-center gap-x-2 text-xs text-muted">
              <Clock size={13} />
              {medicine.times.map(formatTime).join(", ")}
            </p>
          )}
        </div>

        {editing ? null : confirming ? (
          <span className="flex items-center gap-2">
            <button
              type="button"
              disabled={removing}
              onClick={() => onRemove(medicine.id)}
              className="chip cursor-pointer !border-danger !text-danger"
            >
              {removing ? "Removing" : "Yes, remove"}
            </button>
            <button type="button" onClick={() => setConfirming(false)} className="chip cursor-pointer">
              Keep
            </button>
          </span>
        ) : (
          <span className="flex items-center gap-2">
          <button type="button" onClick={() => setEditing(true)} aria-label={`Edit ${medicine.brand}`} className="chip cursor-pointer">
            <Pencil size={13} />
            Edit
          </button>
          <button
            type="button"
            onClick={() => setConfirming(true)}
            aria-label={`Remove ${medicine.brand}`}
            className="chip cursor-pointer hover:!text-danger"
          >
            <Trash2 size={13} />
            Remove
          </button>
          </span>
        )}
      </div>

      {editing && (
        <EditForm
          medicine={medicine}
          saving={saving}
          onCancel={() => setEditing(false)}
          onSave={async (values) => {
            const done = await onSave(medicine.id, values);
            if (done) setEditing(false);
          }}
        />
      )}
    </motion.li>
  );
}
