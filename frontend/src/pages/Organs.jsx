import { motion } from "framer-motion";
import { RefreshCw, WifiOff } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import BodyMap from "../components/BodyMap.jsx";
import GlassCard from "../components/GlassCard.jsx";
import { useLanguage } from "../lib/language.jsx";
import { textProps } from "../lib/textProps.js";
import OrganBar from "../components/OrganBar.jsx";
import ScoreRing from "../components/ScoreRing.jsx";
import { container, item } from "../components/motion.js";
import { fetchLabs, fetchOrgans, fetchOverview } from "../lib/api.js";

const SOURCE_NAMES = { medicine: "Medicine", condition: "Condition", lab: "Lab result", age: "Age" };
const LAB_TONES = { normal: "ok", high: "danger", low: "warn" };
const LAB_WORDS = { normal: "Normal", high: "High", low: "Low" };
const KEY_LABS = ["creatinine", "egfr", "alt", "potassium", "inr", "hba1c"];

function DetailCard({ organ, lang }) {
  const props = textProps(lang);
  return (
    <div className="glass-card p-5">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h2 className="text-lg font-extrabold leading-tight">{organ.label}</h2>
          <p className="text-xs text-muted">
            {organ.level === "high" ? "High" : organ.level === "moderate" ? "Moderate" : "Low"} load, {organ.percent} percent
          </p>
        </div>
      </div>
      <div className="mt-3">
        <OrganBar organ={organ} compact />
      </div>
      <p {...props} className={`${props.className || ""} well mt-4 p-3 text-sm leading-relaxed`}>
        {organ.advice[lang]}
      </p>
      <h3 className="mt-4 text-sm font-extrabold">What adds load</h3>
      {organ.contributors.length === 0 ? (
        <p className="mt-2 text-sm text-muted">Nothing is adding load right now.</p>
      ) : (
        <ul className="mt-2 max-h-44 space-y-1.5 overflow-y-auto pr-1">
          {organ.contributors.map((entry, index) => (
            <li key={`${entry.source}-${index}`} className="well flex items-center justify-between gap-2 px-3 py-2">
              <span className="min-w-0 text-sm">
                <span className="font-bold">{entry.source}</span>
                <span className="ml-2 text-xs text-muted">{SOURCE_NAMES[entry.type]}</span>
              </span>
              <span className="chip shrink-0">+{entry.points}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default function Organs() {
  const [state, setState] = useState(null);
  const [failed, setFailed] = useState(false);
  const { lang } = useLanguage();
  const [selected, setSelected] = useState("kidney");

  const load = useCallback(() => {
    return Promise.all([fetchOrgans(), fetchOverview(), fetchLabs()])
      .then(([organs, overview, labs]) => {
        setState({ organs: organs.organs, overview, labs: labs.results });
        setFailed(false);
      })
      .catch(() => setFailed(true));
  }, []);

  useEffect(() => {
    load();
    const id = setInterval(load, 10000);
    return () => clearInterval(id);
  }, [load]);

  if (failed && !state) {
    return (
      <GlassCard className="mx-auto mt-10 max-w-xl p-8 text-center">
        <span className="icon-orb tone-danger mx-auto">
          <WifiOff size={22} />
        </span>
        <h2 className="mt-4 text-xl font-extrabold">The local engine is not reachable</h2>
        <p className="mt-2 text-sm text-muted">Start the project with docker compose up and try again.</p>
        <button type="button" onClick={load} className="btn-accent mt-6 cursor-pointer">
          <RefreshCw size={16} />
          Try again
        </button>
      </GlassCard>
    );
  }

  if (!state) {
    return (
      <div aria-busy="true" aria-label="Loading organ load">
        <div className="skeleton mb-6 h-20 w-full max-w-md" />
        <div className="skeleton h-[32rem] w-full" />
      </div>
    );
  }

  const { organs, overview, labs } = state;
  const active = organs.find((organ) => organ.key === selected) || organs[0];
  const patient = overview.patient;
  const keyLabs = KEY_LABS.map((key) => labs.find((result) => result.test === key)).filter(Boolean).slice(0, 4);

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-6">
        <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">Organ Stress Meter</h1>
        <p className="mt-1.5 text-sm text-muted">
          Tap a dot on the body to see why that organ is under load. The dots and bars move when you add a medicine.
        </p>
      </motion.div>

      <div className="grid gap-4 lg:grid-cols-12">
        <GlassCard className="p-4 sm:p-6 lg:col-span-8">
          <BodyMap organs={organs} selected={active.key} onSelect={setSelected} card={<DetailCard organ={active} lang={lang} />} />
          <p className="mt-4 text-xs leading-relaxed text-muted">
            A guide, not a diagnosis. Under 35 is low, 35 to 64 is moderate, 65 and above is high. The number on each dot is how many things add load.
          </p>
        </GlassCard>

        <div className="space-y-4 lg:col-span-4">
          <GlassCard className="p-5">
            <p className="text-lg font-extrabold">{patient.name}</p>
            <p className="text-sm text-muted">
              {patient.age} years, {patient.sex}
            </p>
            {keyLabs.length > 0 && (
              <div className="mt-4 grid grid-cols-2 gap-2">
                {keyLabs.map((result) => (
                  <Link key={result.test} to="/labs" className={`well block p-3 tone-${LAB_TONES[result.status]}`}>
                    <p className="text-[11px] font-semibold text-muted">
                      {result.name} <span style={{ color: "var(--tone)" }}>{LAB_WORDS[result.status]}</span>
                    </p>
                    <p className="mt-0.5 text-lg font-extrabold">
                      {result.value} <span className="text-xs font-medium text-muted">{result.unit}</span>
                    </p>
                  </Link>
                ))}
              </div>
            )}
          </GlassCard>

          <GlassCard className="flex flex-col items-center p-5">
            <h2 className="mb-2 self-start text-sm font-extrabold">Safety score</h2>
            <ScoreRing value={overview.score.value} label={overview.score.label} size={170} />
            <p className="mt-3 text-center text-xs leading-relaxed text-muted">{overview.score.reason}</p>
          </GlassCard>

          <GlassCard className="p-5">
            <h2 className="mb-3 text-sm font-extrabold">All organs</h2>
            <div className="space-y-3">
              {organs.map((organ) => (
                <button
                  key={organ.key}
                  type="button"
                  onClick={() => setSelected(organ.key)}
                  aria-pressed={active.key === organ.key}
                  className={`well block w-full cursor-pointer p-3 text-left ${active.key === organ.key ? "ring-1 ring-accent" : ""}`}
                >
                  <OrganBar organ={organ} compact />
                </button>
              ))}
            </div>
          </GlassCard>
        </div>
      </div>
    </motion.div>
  );
}
