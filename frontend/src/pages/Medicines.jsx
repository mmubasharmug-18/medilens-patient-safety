import { AnimatePresence, motion } from "framer-motion";
import { CircleCheck, RefreshCw, TriangleAlert, WifiOff } from "lucide-react";
import { useState } from "react";
import AddMedicine from "../components/AddMedicine.jsx";
import AlertItem from "../components/AlertItem.jsx";
import GlassCard from "../components/GlassCard.jsx";
import MedicineCard from "../components/MedicineCard.jsx";
import { container, item } from "../components/motion.js";
import { fetchMedicines, removeMedicine, updateMedicine } from "../lib/api.js";
import { useFetch } from "../lib/hooks.js";

function Skeleton() {
  return (
    <div aria-busy="true" aria-label="Loading medicines">
      <div className="skeleton mb-6 h-20 w-full max-w-md" />
      <div className="grid gap-4 lg:grid-cols-12">
        <div className="skeleton h-96 lg:col-span-7" />
        <div className="skeleton h-96 lg:col-span-5" />
      </div>
    </div>
  );
}

function ErrorCard({ onRetry }) {
  return (
    <GlassCard className="mx-auto mt-10 max-w-xl p-8 text-center">
      <span className="icon-orb tone-danger mx-auto">
        <WifiOff size={22} />
      </span>
      <h2 className="mt-4 text-xl font-extrabold">The local engine is not reachable</h2>
      <p className="mt-2 text-sm text-muted">Start the project with docker compose up and try again.</p>
      <button type="button" onClick={onRetry} className="btn-accent mt-6 cursor-pointer">
        <RefreshCw size={16} />
        Try again
      </button>
    </GlassCard>
  );
}

export default function Medicines() {
  const { data, error, loading, reload } = useFetch(() => fetchMedicines());
  const [notice, setNotice] = useState(null);
  const [removingId, setRemovingId] = useState(null);
  const [failure, setFailure] = useState("");
  const [savingId, setSavingId] = useState(null);

  if (loading && !data) return <Skeleton />;
  if (error || !data) return <ErrorCard onRetry={reload} />;

  const { medicines, alerts } = data;
  const duplicates = alerts.filter((alert) => alert.kind === "duplicate");

  function handleAdded(result) {
    const found = result.new_alerts;
    const added = result.medicines.find((entry) => entry.id === result.added_id);
    setNotice({
      brand: added ? added.brand : "Medicine",
      alerts: found,
      serious: found.filter((alert) => alert.severity === "major").length,
    });
    reload();
  }

  async function handleSave(id, values) {
    setSavingId(id);
    setFailure("");
    try {
      await updateMedicine(id, values);
      reload();
      return true;
    } catch (problem) {
      setFailure(problem.message);
      return false;
    } finally {
      setSavingId(null);
    }
  }

  async function handleRemove(id) {
    setRemovingId(id);
    setFailure("");
    try {
      await removeMedicine(id);
      setNotice(null);
      reload();
    } catch (problem) {
      setFailure(problem.message);
    } finally {
      setRemovingId(null);
    }
  }

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-6">
        <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">My Medicines</h1>
        <p className="mt-1.5 text-sm text-muted">
          Every medicine shows its brand and its generic salt, so two brands of the same salt are caught.
        </p>
      </motion.div>

      <AnimatePresence>
        {notice && (
          <motion.div
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            role="status"
            className={`glass-card mb-4 flex items-start gap-3 p-4 ${notice.serious > 0 ? "tone-danger" : notice.alerts.length > 0 ? "tone-warn" : "tone-ok"}`}
          >
            <span className="icon-orb !h-9 !w-9 !rounded-xl">
              {notice.alerts.length > 0 ? <TriangleAlert size={18} /> : <CircleCheck size={18} />}
            </span>
            <div className="min-w-0 flex-1 text-sm">
              <p className="font-bold text-ink">
                {notice.brand} added.{" "}
                {notice.alerts.length === 0
                  ? "No safety problems found."
                  : `${notice.alerts.length} new ${notice.alerts.length === 1 ? "warning" : "warnings"} found${
                      notice.serious ? `, ${notice.serious} serious` : ""
                    }.`}
              </p>
              {notice.alerts[0] && <p className="mt-0.5 text-muted">{notice.alerts[0].effect}</p>}
            </div>
            <button type="button" onClick={() => setNotice(null)} className="chip cursor-pointer">
              Close
            </button>
          </motion.div>
        )}
      </AnimatePresence>

      {failure && <p className="mb-4 text-sm font-semibold text-danger">{failure}</p>}

      <div className="grid gap-4 lg:grid-cols-12">
        <GlassCard className="p-6 lg:col-span-7">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-lg font-extrabold">Current medicines</h2>
            <span className="chip">{medicines.length} in total</span>
          </div>

          {duplicates.length > 0 && (
            <ul className="mb-4 space-y-3">
              {duplicates.map((alert) => (
                <AlertItem key={alert.id} alert={alert} />
              ))}
            </ul>
          )}

          {medicines.length === 0 ? (
            <p className="well p-5 text-sm text-muted">No medicines yet. Add the first one from the panel.</p>
          ) : (
            <motion.ul variants={container} className="grid gap-3 xl:grid-cols-2">
              <AnimatePresence initial={false}>
                {medicines.map((medicine) => (
                  <MedicineCard key={medicine.id} medicine={medicine} onRemove={handleRemove} removing={removingId === medicine.id} onSave={handleSave} saving={savingId === medicine.id} />
                ))}
              </AnimatePresence>
            </motion.ul>
          )}
        </GlassCard>

        <div className="lg:col-span-5">
          <AddMedicine onAdded={handleAdded} />
        </div>

        <GlassCard className="p-6 lg:col-span-12">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-lg font-extrabold">Safety checks</h2>
            <span className="text-sm text-muted">
              Duplicates, interactions, lab results, allergies, conditions and age. Most serious first.
            </span>
          </div>
          {alerts.length === 0 ? (
            <p className="well p-5 text-sm text-muted">No problems found for the current medicines.</p>
          ) : (
            <motion.ul variants={container} className={`grid gap-3 ${alerts.length > 1 ? "lg:grid-cols-2" : ""}`}>
              {alerts.map((alert) => (
                <AlertItem key={alert.id} alert={alert} />
              ))}
            </motion.ul>
          )}
        </GlassCard>
      </div>
    </motion.div>
  );
}
