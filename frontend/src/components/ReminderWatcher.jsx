import { AnimatePresence, motion } from "framer-motion";
import { BellRing, X } from "lucide-react";
import { useEffect, useState } from "react";
import { fetchReminders, markDose } from "../lib/api.js";
import { onPopupsChanged, popupsEnabled } from "../lib/popups.js";
import { usePatients } from "../lib/patients.jsx";

const WINDOW_MINUTES = 60;
const CHECK_MS = 30000;

function minutesOf(time) {
  const [hours, minutes] = time.split(":").map(Number);
  return hours * 60 + minutes;
}

function seenKey(patientId, dose, day) {
  return `medilens-seen-${patientId}-${day}-${dose.pm_id}-${dose.original_time}`;
}

function wasSeen(key) {
  try {
    return window.localStorage.getItem(key) === "1";
  } catch (error) {
    return false;
  }
}

function remember(key) {
  try {
    window.localStorage.setItem(key, "1");
  } catch (error) {}
}

export default function ReminderWatcher() {
  const { activeId } = usePatients();
  const [due, setDue] = useState([]);

  useEffect(() => {
    let cancelled = false;

    async function check() {
      if (!popupsEnabled()) return;
      try {
        const data = await fetchReminders(activeId);
        if (cancelled) return;
        const now = new Date();
        const minutesNow = now.getHours() * 60 + now.getMinutes();
        const fresh = data.doses.filter((dose) => {
          const gap = minutesNow - minutesOf(dose.time);
          return !dose.taken && gap >= 0 && gap <= WINDOW_MINUTES && !wasSeen(seenKey(activeId, dose, data.date));
        });
        if (fresh.length === 0) return;
        fresh.forEach((dose) => remember(seenKey(activeId, dose, data.date)));
        setDue((current) => [...current, ...fresh.map((dose) => ({ ...dose, date: data.date, patientId: activeId }))]);
        if ("Notification" in window && Notification.permission === "granted") {
          fresh.forEach((dose) => new Notification("Time for your medicine", { body: `${dose.brand} ${dose.dose}` }));
        }
      } catch (error) {}
    }

    setDue([]);
    check();
    const id = setInterval(check, CHECK_MS);
    const stop = onPopupsChanged(() => {
      if (popupsEnabled()) check();
      else setDue([]);
    });
    return () => {
      cancelled = true;
      clearInterval(id);
      stop();
    };
  }, [activeId]);

  async function take(dose) {
    try {
      await markDose({ pm_id: dose.pm_id, time: dose.original_time, date: dose.date, taken: true }, dose.patientId);
    } catch (error) {}
    dismiss(dose);
  }

  function dismiss(dose) {
    setDue((current) => current.filter((entry) => !(entry.pm_id === dose.pm_id && entry.original_time === dose.original_time)));
  }

  return (
    <div className="pointer-events-none fixed right-4 top-4 z-50 flex w-[min(22rem,calc(100vw-2rem))] flex-col gap-3" aria-live="polite">
      <AnimatePresence>
        {due.map((dose) => (
          <motion.div
            key={`${dose.pm_id}-${dose.original_time}`}
            initial={{ opacity: 0, x: 40 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 40 }}
            className="glass-card tone-accent pointer-events-auto flex items-start gap-3 p-4"
            role="alert"
          >
            <span className="icon-orb !h-9 !w-9 !rounded-xl">
              <BellRing size={18} />
            </span>
            <div className="min-w-0 flex-1">
              <p className="text-sm font-extrabold">Time for {dose.brand}</p>
              <p className="text-xs text-muted">
                {dose.dose} at {dose.time}
              </p>
              <button type="button" onClick={() => take(dose)} className="chip mt-2 cursor-pointer !border-accent !text-accent">
                Mark as taken
              </button>
            </div>
            <button type="button" onClick={() => dismiss(dose)} aria-label="Dismiss" className="cursor-pointer text-muted">
              <X size={16} />
            </button>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  );
}
