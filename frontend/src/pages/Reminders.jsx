import { motion } from "framer-motion";
import { Bell, BellOff, Check, Moon, Settings as SettingsIcon } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";
import GlassCard from "../components/GlassCard.jsx";
import { container, item } from "../components/motion.js";
import { fetchReminders, markDose, saveReminderSettings } from "../lib/api.js";
import { useFetch } from "../lib/hooks.js";
import { popupsEnabled, setPopupsEnabled } from "../lib/popups.js";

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

function RemindersBody() {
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

export default function Reminders() {
  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-6">
        <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">Reminders</h1>
        <p className="mt-1.5 text-sm text-muted">Every dose for the selected profile. Add, edit or switch profiles in Settings.</p>
      </motion.div>
      <GlassCard className="p-6">
        <RemindersBody />
        <Link to="/settings" className="chip mt-5 inline-flex cursor-pointer">
          <SettingsIcon size={13} />
          Settings
        </Link>
      </GlassCard>
    </motion.div>
  );
}
