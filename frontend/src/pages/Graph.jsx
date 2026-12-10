import { motion } from "framer-motion";
import { RefreshCw, WifiOff } from "lucide-react";
import { useState } from "react";
import AlertItem from "../components/AlertItem.jsx";
import GlassCard from "../components/GlassCard.jsx";
import InteractionGraph from "../components/InteractionGraph.jsx";
import SeverityBadge from "../components/SeverityBadge.jsx";
import { container, item } from "../components/motion.js";
import { fetchGraph } from "../lib/api.js";
import { useFetch } from "../lib/hooks.js";

const LEGEND = [
  { level: "major", label: "Serious", color: "var(--danger)" },
  { level: "moderate", label: "Moderate", color: "var(--warn)" },
  { level: "minor", label: "Minor", color: "var(--ok)" },
];

function Skeleton() {
  return (
    <div aria-busy="true" aria-label="Loading graph">
      <div className="skeleton mb-6 h-20 w-full max-w-md" />
      <div className="grid gap-4 lg:grid-cols-12">
        <div className="skeleton h-[28rem] lg:col-span-8" />
        <div className="skeleton h-[28rem] lg:col-span-4" />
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

function Detail({ graph, selected, onSelect }) {
  if (!selected) {
    return (
      <p className="well p-5 text-sm leading-relaxed text-muted">
        Select a line to see why two medicines clash, or select a medicine to see everything connected to it.
      </p>
    );
  }

  if (selected.type === "edge") {
    const edge = graph.edges.find((entry) => entry.id === selected.id);
    if (!edge) return null;
    return (
      <ul>
        <AlertItem alert={edge} />
      </ul>
    );
  }

  const node = graph.nodes.find((entry) => entry.id === selected.id);
  if (!node) return null;
  const linked = graph.edges.filter((edge) => edge.source === node.id || edge.target === node.id);

  return (
    <div className="well p-5">
      <h3 className="text-base font-extrabold">{node.brand}</h3>
      <p className="mt-0.5 text-xs text-muted">
        {node.salt}, {node.strength}
      </p>
      {linked.length === 0 ? (
        <p className="mt-3 text-sm text-muted">No interactions with the other medicines.</p>
      ) : (
        <ul className="mt-3 space-y-2">
          {linked.map((edge) => (
            <li key={edge.id}>
              <button
                type="button"
                onClick={() => onSelect({ type: "edge", id: edge.id })}
                className="flex w-full cursor-pointer items-center justify-between gap-3 rounded-xl px-2 py-1.5 text-left text-sm font-semibold hover:bg-[var(--line)]"
              >
                <span className="min-w-0 truncate">{edge.medicines.filter((name) => name !== node.brand).join(", ")}</span>
                <SeverityBadge level={edge.severity} />
              </button>
            </li>
          ))}
        </ul>
      )}
      {node.profile_alerts > 0 && (
        <p className="mt-3 text-xs text-muted">
          {node.profile_alerts} more {node.profile_alerts === 1 ? "warning" : "warnings"} from the patient profile or lab results are listed below.
        </p>
      )}
    </div>
  );
}

export default function Graph() {
  const { data, error, loading, reload } = useFetch(() => fetchGraph());
  const [selected, setSelected] = useState(null);

  if (loading && !data) return <Skeleton />;
  if (error || !data) return <ErrorCard onRetry={reload} />;

  const { nodes, edges, summary, profile_alerts: profileAlerts } = data;
  const counts = summary.severity_counts;

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-6">
        <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">Interaction Graph</h1>
        <p className="mt-1.5 text-sm text-muted">
          Each circle is a medicine. A line means the two clash. Thicker and redder means more serious.
        </p>
      </motion.div>

      <div className="grid gap-4 lg:grid-cols-12">
        <GlassCard className="p-4 sm:p-6 lg:col-span-8">
          <div className="mb-2 flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-lg font-extrabold">Medicine network</h2>
            <ul className="flex flex-wrap items-center gap-3">
              {LEGEND.map((entry) => (
                <li key={entry.level} className="flex items-center gap-2 text-xs font-semibold text-muted">
                  <span className="inline-block h-1.5 w-6 rounded-full" style={{ background: entry.color }} />
                  {entry.label}: {counts[entry.level]}
                </li>
              ))}
            </ul>
          </div>

          {nodes.length >= 2 && edges.length === 0 && (
            <p className="well mt-3 p-4 text-center text-sm font-semibold text-ok">No known interactions between these medicines.</p>
          )}

          {nodes.length < 2 ? (
            <p className="well mt-4 p-6 text-sm text-muted">Add at least two medicines to see how they connect.</p>
          ) : (
            <div className={nodes.length <= 3 ? "mx-auto max-w-md" : ""}>
              <InteractionGraph nodes={nodes} edges={edges} selected={selected} onSelect={setSelected} />
            </div>
          )}
        </GlassCard>

        <GlassCard className="p-6 lg:col-span-4">
          <h2 className="text-lg font-extrabold">Details</h2>
          {summary.most_connected && (
            <p className="mt-1 text-sm text-muted">
              Most connected: <span className="font-bold text-ink">{summary.most_connected}</span>
            </p>
          )}
          <div className="mt-4">
            <Detail graph={data} selected={selected} onSelect={setSelected} />
          </div>
          {selected && (
            <button type="button" onClick={() => setSelected(null)} className="chip mt-4 cursor-pointer">
              Clear selection
            </button>
          )}
        </GlassCard>

        {edges.length > 0 && (
          <GlassCard className="p-6 lg:col-span-12">
            <h2 className="mb-4 text-lg font-extrabold">All connections</h2>
            <motion.ul variants={container} className="grid gap-3 lg:grid-cols-2">
              {edges.map((edge) => (
                <AlertItem key={edge.id} alert={edge} />
              ))}
            </motion.ul>
          </GlassCard>
        )}

        {profileAlerts.length > 0 && (
          <GlassCard className="p-6 lg:col-span-12">
            <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-lg font-extrabold">Warnings from the patient profile and lab results</h2>
              <span className="text-sm text-muted">Allergies, conditions and age</span>
            </div>
            <motion.ul variants={container} className="grid gap-3 lg:grid-cols-2">
              {profileAlerts.map((alert) => (
                <AlertItem key={alert.id} alert={alert} />
              ))}
            </motion.ul>
          </GlassCard>
        )}
      </div>
    </motion.div>
  );
}
