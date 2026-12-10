import { motion } from "framer-motion";
import { Bell, BellOff, Check, Moon, Pencil, Plus, Trash2, UserRound } from "lucide-react";
import { useEffect, useState } from "react";
import GlassCard from "../components/GlassCard.jsx";
import { container, item } from "../components/motion.js";
import { createPatient, deletePatient, fetchReminders, markDose, saveReminderSettings, updatePatient } from "../lib/api.js";
import { useFetch } from "../lib/hooks.js";
import { usePatients } from "../lib/patients.jsx";
import { popupsEnabled, setPopupsEnabled } from "../lib/popups.js";

function splitList(text) {
  return text
    .split(",")
    .map((entry) => entry.trim())
    .filter(Boolean);
}

const EMPTY = { name: "", age: "", sex: "Male", conditions: "", allergies: "" };

function ProfileForm({ initial = EMPTY, submitLabel = "Add profile", idPrefix = "p", onSubmit, onCancel }) {
  const [form, setForm] = useState(initial);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  function set(field, value) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  async function submit(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      await onSubmit({
        name: form.name,
        age: Number(form.age),
        sex: form.sex,
        conditions: splitList(form.conditions),
        allergies: splitList(form.allergies),
      });
      if (initial === EMPTY) setForm(EMPTY);
    } catch (failure) {
      setError(failure.message);
    } finally {
      setSaving(false);
    }
  }

  const field = "well mt-1.5 w-full bg-transparent px-4 py-2.5 text-sm font-medium text-ink outline-none";

  return (
    <form onSubmit={submit} className="mt-4 space-y-3">
      <div className="grid gap-3 sm:grid-cols-3">
        <div className="sm:col-span-1">
          <label htmlFor={`${idPrefix}-name`} className="text-[13px] font-semibold text-muted">
            Name
          </label>
          <input id={`${idPrefix}-name`} value={form.name} onChange={(event) => set("name", event.target.value)} maxLength={60} required className={field} />
        </div>
        <div>
          <label htmlFor={`${idPrefix}-age`} className="text-[13px] font-semibold text-muted">
            Age
          </label>
          <input id={`${idPrefix}-age`} type="number" min="0" max="120" value={form.age} onChange={(event) => set("age", event.target.value)} required className={field} />
        </div>
        <div>
          <label htmlFor={`${idPrefix}-sex`} className="text-[13px] font-semibold text-muted">
            Sex
          </label>
          <select id={`${idPrefix}-sex`} value={form.sex} onChange={(event) => set("sex", event.target.value)} className={field}>
            <option>Male</option>
            <option>Female</option>
          </select>
        </div>
      </div>
      <div>
        <label htmlFor={`${idPrefix}-cond`} className="text-[13px] font-semibold text-muted">
          Conditions, separated by commas
        </label>
        <input id={`${idPrefix}-cond`} value={form.conditions} onChange={(event) => set("conditions", event.target.value)} placeholder="Asthma, High blood pressure" className={field} />
      </div>
      <div>
        <label htmlFor={`${idPrefix}-all`} className="text-[13px] font-semibold text-muted">
          Allergies, separated by commas
        </label>
        <input id={`${idPrefix}-all`} value={form.allergies} onChange={(event) => set("allergies", event.target.value)} placeholder="Penicillin" className={field} />
      </div>
      <button type="submit" disabled={saving || !form.name.trim() || form.age === ""} className="btn-accent cursor-pointer disabled:opacity-50">
        {submitLabel === "Add profile" && <Plus size={16} />}
        {saving ? "Saving" : submitLabel}
      </button>
      {onCancel && (
        <button type="button" onClick={onCancel} className="chip ml-2 cursor-pointer">
          Cancel
        </button>
      )}
      {error && <p className="text-sm font-semibold text-danger">{error}</p>}
    </form>
  );
}

const PERIODS = [
  { key: "morning", label: "Morning" },
  { key: "afternoon", label: "Afternoon" },
  { key: "evening", label: "Evening" },
  { key: "night", label: "Night" },
];

function periodOf(time) {
  const hour = Number(time.split(":")[0]);
  if (hour >= 5 && hour < 12) return "morning";
  if (hour >= 12 && hour < 17) return "afternoon";
  if (hour >= 17 && hour < 21) return "evening";
  return "night";
}

function Reminders() {
  const { data, error, loading, reload } = useFetch(() => fetchReminders());
  const [settings, setSettings] = useState(null);
  const [problem, setProblem] = useState("");
  const [permission, setPermission] = useState(() => ("Notification" in window ? Notification.permission : "unsupported"));
  const [popups, setPopups] = useState(popupsEnabled());

  if (loading && !data) return <div className="skeleton h-64 w-full" />;
  if (error || !data) return <p className="text-sm text-muted">Reminders could not be loaded.</p>;

  const current = settings || data.settings;

  async function toggle(dose) {
    setProblem("");
    try {
      await markDose({ pm_id: dose.pm_id, time: dose.original_time, date: data.date, taken: !dose.taken });
      reload();
    } catch (failure) {
      setProblem(failure.message);
    }
  }

  async function update(next) {
    setSettings(next);
    setProblem("");
    try {
      await saveReminderSettings(next);
      setSettings(null);
      reload();
    } catch (failure) {
      setProblem(failure.message);
      setSettings(null);
    }
  }

  async function askPermission() {
    if (!("Notification" in window)) return;
    setPermission(await Notification.requestPermission());
  }

  const percent = data.total === 0 ? 0 : Math.round((data.taken / data.total) * 100);

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-extrabold">Today's reminders</h2>
          <p className="text-sm text-muted">
            {data.taken} of {data.total} doses taken
          </p>
        </div>
        <button
          type="button"
          role="switch"
          aria-checked={popups}
          onClick={() => {
            setPopupsEnabled(!popups);
            setPopups(!popups);
          }}
          className="chip cursor-pointer"
        >
          {popups ? <Bell size={13} /> : <BellOff size={13} />}
          Pop-up reminders {popups ? "on" : "off"}
        </button>
        {popups && permission === "default" && (
          <button type="button" onClick={askPermission} className="chip cursor-pointer">
            Also show on screen outside the app
          </button>
        )}
      </div>

      <div className="mt-3 h-2.5 w-full overflow-hidden rounded-full" style={{ background: "var(--track)" }} role="progressbar" aria-valuenow={percent} aria-valuemin={0} aria-valuemax={100} aria-label="Doses taken today">
        <motion.div className="h-full rounded-full" style={{ background: "linear-gradient(90deg, var(--ok), var(--accent))" }} animate={{ width: `${percent}%` }} transition={{ type: "spring", stiffness: 80, damping: 18 }} />
      </div>

      {data.doses.length === 0 ? (
        <p className="well mt-4 p-5 text-sm text-muted">No dose times are set. Add dose times when adding a medicine.</p>
      ) : (
        <div className="mt-4 space-y-4">
          {PERIODS.map((period) => {
            const rows = data.doses.filter((dose) => periodOf(dose.time) === period.key);
            if (rows.length === 0) return null;
            return (
              <div key={period.key}>
                <p className="mb-2 text-xs font-extrabold uppercase tracking-wide text-muted">{period.label}</p>
                <ul className="space-y-2">
          {rows.map((dose) => (
            <li key={`${dose.pm_id}-${dose.original_time}`} className="well flex items-center gap-3 px-4 py-3">
              <button
                type="button"
                onClick={() => toggle(dose)}
                aria-pressed={dose.taken}
                aria-label={`${dose.taken ? "Unmark" : "Mark"} ${dose.brand} at ${dose.time} as taken`}
                className={`grid h-7 w-7 shrink-0 cursor-pointer place-items-center rounded-lg border ${dose.taken ? "border-ok bg-ok text-white" : "border-[var(--line)] text-transparent"}`}
              >
                <Check size={16} />
              </button>
              <span className="w-14 shrink-0 text-sm font-extrabold">{dose.time}</span>
              <span className="min-w-0 flex-1 text-sm">
                <span className="font-bold">{dose.brand}</span> <span className="text-muted">{dose.dose}</span>
              </span>
              {data.settings.ramadan && dose.time !== dose.original_time && <span className="chip hidden sm:inline-flex">Usually {dose.original_time}</span>}
            </li>
          ))}
                </ul>
              </div>
            );
          })}
        </div>
      )}

      <div className="well mt-5 p-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <span className="flex items-center gap-2 text-sm font-bold">
            <Moon size={16} className="text-accent" />
            Ramadan mode
          </span>
          <button
            type="button"
            role="switch"
            aria-checked={current.ramadan}
            aria-label="Ramadan mode"
            onClick={() => update({ ...current, ramadan: !current.ramadan })}
            className={`relative h-7 w-12 cursor-pointer rounded-full border ${current.ramadan ? "border-accent" : "border-[var(--line)]"}`}
            style={{ background: current.ramadan ? "var(--accent)" : "var(--track)" }}
          >
            <span className="absolute top-0.5 h-5 w-5 rounded-full bg-white transition-all" style={{ left: current.ramadan ? "1.5rem" : "0.2rem" }} />
          </button>
        </div>
        <p className="mt-2 text-xs leading-relaxed text-muted">
          Moves every dose between Iftar and Suhoor. Your saved dose times are not changed.
        </p>
        {current.ramadan && (
          <>
            <div className="mt-3 flex flex-wrap gap-3">
              <label className="flex items-center gap-2 text-xs font-semibold text-muted">
                Suhoor
                <input type="time" value={current.suhoor} onChange={(event) => event.target.value && update({ ...current, suhoor: event.target.value })} className="well bg-transparent px-2 py-1.5 text-sm text-ink outline-none" />
              </label>
              <label className="flex items-center gap-2 text-xs font-semibold text-muted">
                Iftar
                <input type="time" value={current.iftar} onChange={(event) => event.target.value && update({ ...current, iftar: event.target.value })} className="well bg-transparent px-2 py-1.5 text-sm text-ink outline-none" />
              </label>
            </div>
            {data.ramadan_review.length > 0 && (
              <p className="mt-3 text-xs font-semibold leading-relaxed text-warn">
                Ask your doctor before fasting with {data.ramadan_review.join(", ")}. The dose or timing may need to change.
              </p>
            )}
          </>
        )}
      </div>
      {problem && <p className="mt-3 text-sm font-semibold text-danger">{problem}</p>}
    </>
  );
}

export default function Family() {
  const { patients, activeId, select, refresh } = usePatients();
  const [failure, setFailure] = useState("");
  const [editingId, setEditingId] = useState(null);

  useEffect(() => {
    refresh();
  }, [refresh]);

  async function remove(patient) {
    setFailure("");
    try {
      await deletePatient(patient.id);
      const list = await refresh();
      if (patient.id === activeId && list.length > 0) select(list[0].id);
    } catch (problem) {
      setFailure(problem.message);
    }
  }

  async function create(payload) {
    const result = await createPatient(payload);
    await refresh();
    select(result.id);
  }

  async function save(id, payload) {
    await updatePatient(id, payload);
    await refresh();
    setEditingId(null);
  }

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-6">
        <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">Family and Reminders</h1>
        <p className="mt-1.5 text-sm text-muted">One profile for each person. Every check, lab result and reminder follows the selected profile.</p>
      </motion.div>

      <div className="grid gap-4 lg:grid-cols-12">
        <GlassCard className="p-6 lg:col-span-6">
          <h2 className="text-lg font-extrabold">Profiles</h2>
          <ul className="mt-4 space-y-3">
            {patients.map((patient) => (
              <li key={patient.id} className={`well flex flex-wrap items-center gap-3 p-4 ${patient.id === activeId ? "ring-1 ring-accent" : ""}`}>
                <span className="icon-orb !h-10 !w-10 !rounded-xl">
                  <UserRound size={18} />
                </span>
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-bold">
                    {patient.name}{patient.name === "Demo Patient" ? " (sample data)" : ""} <span className="font-medium text-muted">{patient.age} years, {patient.sex}</span>
                  </p>
                  <p className="text-xs text-muted">
                    {patient.medicine_count} medicines, {patient.alert_count} alerts
                    {patient.major_alerts > 0 ? `, ${patient.major_alerts} major` : ""}
                  </p>
                  {(patient.conditions.length > 0 || patient.allergies.length > 0) && (
                    <p className="mt-1 text-xs text-muted">
                      {[...patient.conditions, ...patient.allergies.map((allergy) => `Allergy: ${allergy}`)].join(", ")}
                    </p>
                  )}
                </div>
                {patient.id === activeId ? (
                  <span className="chip text-ok">Selected</span>
                ) : (
                  <button type="button" onClick={() => select(patient.id)} className="chip cursor-pointer !border-accent !text-accent">
                    Switch
                  </button>
                )}
                <button type="button" onClick={() => setEditingId(patient.id)} aria-label={`Edit ${patient.name}`} className="chip cursor-pointer">
                  <Pencil size={13} />
                  Edit
                </button>
                {editingId === patient.id && (
                  <div className="w-full border-t border-[var(--line)] pt-3">
                    <ProfileForm
                      idPrefix={`edit-${patient.id}`}
                      submitLabel="Save changes"
                      initial={{
                        name: patient.name,
                        age: String(patient.age),
                        sex: patient.sex,
                        conditions: patient.conditions.join(", "),
                        allergies: patient.allergies.join(", "),
                      }}
                      onSubmit={(payload) => save(patient.id, payload)}
                      onCancel={() => setEditingId(null)}
                    />
                  </div>
                )}
                {patients.length > 1 && (
                  <button type="button" onClick={() => remove(patient)} aria-label={`Delete ${patient.name}`} className="chip cursor-pointer">
                    <Trash2 size={13} />
                  </button>
                )}
              </li>
            ))}
          </ul>
          {failure && <p className="mt-3 text-sm font-semibold text-danger">{failure}</p>}
          <h3 className="mt-6 text-base font-extrabold">Add a profile</h3>
          <ProfileForm onSubmit={create} />
        </GlassCard>

        <GlassCard className="p-6 lg:col-span-6">
          <Reminders />
        </GlassCard>
      </div>
    </motion.div>
  );
}
