import { motion } from "framer-motion";
import { Link } from "react-router-dom";
import { Clock, Pill, RefreshCw, TriangleAlert, WifiOff, Activity } from "lucide-react";
import AlertItem from "../components/AlertItem.jsx";
import AnimatedNumber from "../components/AnimatedNumber.jsx";
import GlassCard from "../components/GlassCard.jsx";
import OrganBar from "../components/OrganBar.jsx";
import ScoreRing from "../components/ScoreRing.jsx";
import SeverityDonut from "../components/SeverityDonut.jsx";
import StatCard from "../components/StatCard.jsx";
import { container, item } from "../components/motion.js";
import { fetchOverview } from "../lib/api.js";
import { useLanguage } from "../lib/language.jsx";
import { formatIn, formatTime, groupDoses, nextDoseGroup } from "../lib/doses.js";
import { useFetch, useNow } from "../lib/hooks.js";

function OverviewSkeleton() {
  return (
    <div aria-busy="true" aria-label="Loading overview">
      <div className="skeleton mb-6 h-24 w-full max-w-xl" />
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[0, 1, 2, 3].map((index) => (
          <div key={index} className="skeleton h-36" />
        ))}
      </div>
      <div className="mt-4 grid gap-4 lg:grid-cols-12">
        <div className="skeleton h-96 lg:col-span-5" />
        <div className="skeleton h-96 lg:col-span-3" />
        <div className="skeleton h-96 lg:col-span-4" />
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
      <p className="mt-2 text-sm leading-relaxed text-muted">
        MEDILENS needs its backend running on this laptop. Start the project with
        <span className="mx-1 rounded-md bg-[var(--chip)] px-1.5 py-0.5 font-mono text-xs text-ink">docker compose up</span>
        and try again.
      </p>
      <button type="button" onClick={onRetry} className="btn-accent mt-6 cursor-pointer">
        <RefreshCw size={16} />
        Try again
      </button>
    </GlassCard>
  );
}

export default function Overview() {
  const { data, error, loading, reload } = useFetch(() => fetchOverview());
  const now = useNow();
  const { lang } = useLanguage();

  if (loading && !data) return <OverviewSkeleton />;
  if (error || !data) {
    return (
      <motion.div variants={container} initial="hidden" animate="show">
        <ErrorCard onRetry={reload} />
      </motion.div>
    );
  }

  const { patient, stats, score, severity_counts: counts, alerts, doses, database, organs } = data;
  const next = nextDoseGroup(doses, now);
  const doseGroups = groupDoses(doses);
  const today = now.toLocaleDateString(lang === "ur" ? "ur-PK" : undefined, { weekday: "long", day: "numeric", month: "long" });
  const alertTone = stats.major_alerts > 0 ? "danger" : stats.alerts > 0 ? "warn" : "ok";
  const topOrgan = [...organs].sort((a, b) => b.percent - a.percent)[0];
  const organTone = topOrgan ? (topOrgan.level === "high" ? "danger" : topOrgan.level === "moderate" ? "warn" : "ok") : "ok";

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-6 flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="flex items-center gap-3 text-sm font-semibold text-accent">
            {today}
            {lang === "en" && (
              <span lang="ur" dir="rtl" className="font-urdu text-base leading-[2.2] text-muted">
                خوش آمدید
              </span>
            )}
          </p>
          <h1 className="mt-1 text-3xl font-extrabold tracking-tight sm:text-4xl">
            Welcome back, <span className="text-gradient">{patient.name}</span>
          </h1>
          <p className="mt-1.5 text-sm text-muted">Here is today's medicine safety summary.</p>
        </div>
        <div className="flex max-w-md flex-wrap gap-2">
          <span className="chip">
            {patient.age} years, {patient.sex}
          </span>
          {patient.conditions.map((condition) => (
            <span key={condition} className="chip">
              {condition}
            </span>
          ))}
          {patient.allergies.map((allergy) => (
            <span key={allergy} className="chip text-warn">
              <TriangleAlert size={13} />
              Allergy: {allergy}
            </span>
          ))}
        </div>
      </motion.div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          icon={Pill}
          label="My medicines"
          hint={`${stats.distinct_salts} different salts`}
        >
          <AnimatedNumber value={stats.medicines} />
        </StatCard>
        <StatCard
          icon={TriangleAlert}
          label="Active alerts"
          tone={alertTone}
          hint={stats.major_alerts > 0 ? `${stats.major_alerts} major, needs attention` : "No major alerts"}
        >
          <AnimatedNumber value={stats.alerts} />
        </StatCard>
        <StatCard
          icon={Activity}
          label="Highest organ load"
          tone={organTone}
          hint={topOrgan ? `${topOrgan.label}, ${topOrgan.percent}%` : "No data"}
        >
          {topOrgan ? topOrgan.label : "None"}
        </StatCard>
        <StatCard
          icon={Clock}
          label="Next dose"
          hint={
            next
              ? `${next.items[0].brand}${next.items.length > 1 ? ` +${next.items.length - 1} more` : ""}, ${
                  next.tomorrow ? "tomorrow" : formatIn(next.inMinutes)
                }`
              : "No doses scheduled"
          }
        >
          {next ? formatTime(next.time) : "None"}
        </StatCard>
      </div>

      <div className="mt-4 grid gap-4 lg:grid-cols-12">
        <GlassCard className="flex flex-col items-center p-6 lg:col-span-5">
          <h2 className="w-full text-lg font-extrabold">Safety score</h2>
          <div className="my-6">
            <ScoreRing value={score.value} label={score.label} />
          </div>
          <p className="max-w-sm text-center text-sm leading-relaxed text-muted">{score.reason}</p>
        </GlassCard>

        <GlassCard className="p-6 lg:col-span-3">
          <h2 className="mb-5 text-lg font-extrabold">Alerts by severity</h2>
          <SeverityDonut counts={counts} />
        </GlassCard>

        <GlassCard className="flex flex-col p-6 lg:col-span-4">
          <h2 className="mb-4 text-lg font-extrabold">Today's doses</h2>
          <ul className="space-y-2.5">
            {doseGroups.map((group) => {
              const isNext = next && group.time === next.time;
              return (
                <li key={group.time} className={`well flex items-start gap-3 p-3.5 ${isNext ? "ring-1 ring-accent" : ""}`}>
                  <span className={`mt-0.5 w-20 shrink-0 text-sm font-extrabold ${isNext ? "text-accent" : ""}`}>
                    {formatTime(group.time)}
                  </span>
                  <span className="min-w-0 text-sm leading-relaxed text-muted">
                    {group.items.map((entry) => `${entry.brand} ${entry.dose}`).join(", ")}
                  </span>
                </li>
              );
            })}
          </ul>
          <Link to="/reminders" className="chip mt-4 !border-accent !text-accent">
            Mark doses as taken
          </Link>
        </GlassCard>

        <GlassCard className="p-6 lg:col-span-12">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-lg font-extrabold">Organ load</h2>
            <Link to="/organs" className="chip !border-accent !text-accent">
              Details
            </Link>
          </div>
          <div className="grid gap-5 md:grid-cols-3">
            {organs.map((organ) => (
              <OrganBar key={organ.key} organ={organ} compact />
            ))}
          </div>
        </GlassCard>

        <GlassCard className="p-6 lg:col-span-12">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-lg font-extrabold">Recent alerts</h2>
            <span className="flex items-center gap-3 text-sm text-muted">
              Most serious first
              {alerts.length > 6 && (
                <Link to="/medicines" className="chip !border-accent !text-accent">
                  View all {alerts.length}
                </Link>
              )}
            </span>
          </div>
          {alerts.length === 0 ? (
            <p className="well p-5 text-sm text-muted">No known interactions between the current medicines.</p>
          ) : (
            <motion.ul variants={container} className={`grid gap-3 ${alerts.length > 1 ? "lg:grid-cols-2" : ""}`}>
              {alerts.slice(0, 6).map((alert) => (
                <AlertItem key={alert.id} alert={alert} />
              ))}
            </motion.ul>
          )}
        </GlassCard>
      </div>

      <motion.p variants={item} className="mt-6 text-center text-xs leading-relaxed text-muted">
        Local database: {database.salts} salts, {database.brands} brands, {database.interactions} known interactions.
        MEDILENS is a safety helper. It does not replace a doctor or pharmacist.
      </motion.p>
    </motion.div>
  );
}
