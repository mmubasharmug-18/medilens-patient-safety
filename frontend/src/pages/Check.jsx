import { motion } from "framer-motion";
import { ArrowRight, CircleCheck, OctagonAlert, Search, TriangleAlert } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import AlertItem from "../components/AlertItem.jsx";
import AnimatedNumber from "../components/AnimatedNumber.jsx";
import GlassCard from "../components/GlassCard.jsx";
import PhotoImport from "../components/PhotoImport.jsx";
import { container, item } from "../components/motion.js";
import { checkMedicine, matchDrugs } from "../lib/api.js";

const VERDICT_STYLE = {
  avoid: { tone: "danger", Icon: OctagonAlert },
  ask: { tone: "warn", Icon: TriangleAlert },
  ok: { tone: "ok", Icon: CircleCheck },
};

function Change({ value, upIsWorse = true }) {
  if (value === 0) return <span className="chip">No change</span>;
  const worse = upIsWorse ? value > 0 : value < 0;
  return (
    <span className={`chip ${worse ? "text-danger" : "text-ok"}`}>
      {value > 0 ? "+" : ""}
      {value}
    </span>
  );
}

export default function Check() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [fuzzy, setFuzzy] = useState(false);
  const [searching, setSearching] = useState(false);
  const [checking, setChecking] = useState(false);
  const [report, setReport] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const text = query.trim();
    if (text.length < 2) {
      setResults([]);
      return undefined;
    }
    let cancelled = false;
    setSearching(true);
    const timer = setTimeout(() => {
      matchDrugs(text)
        .then((data) => {
          if (cancelled) return;
          setResults(data.results);
          setFuzzy(data.fuzzy);
          setSearching(false);
        })
        .catch(() => {
          if (cancelled) return;
          setResults([]);
          setSearching(false);
        });
    }, 250);
    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [query]);

  async function run(brandId) {
    setChecking(true);
    setError("");
    setResults([]);
    try {
      const data = await checkMedicine(brandId);
      setReport(data);
      setQuery(`${data.candidate.brand} ${data.candidate.strength}`);
    } catch (failure) {
      setError(failure.message);
    } finally {
      setChecking(false);
    }
  }

  const style = report ? VERDICT_STYLE[report.verdict.level] : null;

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-6">
        <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">Check Before You Buy</h1>
        <p className="mt-1.5 text-sm text-muted">
          Type or photograph a medicine before you buy it. Nothing is added to the list until you add it yourself.
        </p>
      </motion.div>

      <div className="grid gap-4 lg:grid-cols-12">
        <GlassCard className="p-6 lg:col-span-5">
          <h2 className="text-lg font-extrabold">Which medicine?</h2>
          <label htmlFor="check-search" className="sr-only">
            Medicine name
          </label>
          <div className="well mt-4 flex items-center gap-3 px-4 py-3">
            <Search size={17} className="shrink-0 text-muted" />
            <input
              id="check-search"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="For example Brufen or Augmentin"
              autoComplete="off"
              className="w-full bg-transparent text-sm font-medium text-ink outline-none placeholder:text-muted"
            />
          </div>
          {searching && <p className="mt-3 text-sm text-muted">Searching</p>}
          {!searching && results.length === 0 && query.trim().length >= 2 && !report && (
            <p className="mt-3 text-sm text-muted">No match in the local drug database.</p>
          )}
          {results.length > 0 && (
            <div className="mt-3">
              {fuzzy && <p className="mb-2 text-xs font-semibold text-warn">No exact match. Did you mean one of these?</p>}
              <ul className="max-h-72 space-y-2 overflow-y-auto pr-1">
                {results.map((drug) => (
                  <li key={drug.brand_id}>
                    <button type="button" onClick={() => run(drug.brand_id)} className="well w-full cursor-pointer px-4 py-3 text-left transition-transform hover:-translate-y-0.5">
                      <span className="block text-sm font-bold">
                        {drug.brand} <span className="font-medium text-muted">{drug.strength}, {drug.form}</span>
                      </span>
                      <span className="block text-xs text-muted">Contains {drug.salt}</span>
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          )}
          <PhotoImport onPick={(entry) => run(entry.brand_id)} />
          {error && <p className="mt-3 text-sm font-semibold text-danger">{error}</p>}
        </GlassCard>

        <div className="lg:col-span-7">
          {checking && <div className="skeleton h-72 w-full" aria-busy="true" aria-label="Checking medicine" />}
          {!checking && !report && (
            <GlassCard className="p-8">
              <p className="text-sm leading-relaxed text-muted">
                The check looks at your current medicines, lab results, allergies, conditions and age. You get a clear answer, the reasons, and how much your safety score and organ load would change.
              </p>
            </GlassCard>
          )}
          {!checking && report && (
            <GlassCard className={`p-6 tone-${style.tone}`}>
              <div className="flex flex-wrap items-start gap-4">
                <span className="icon-orb">
                  <style.Icon size={22} />
                </span>
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-semibold text-muted">
                    {report.candidate.brand} {report.candidate.strength}, contains {report.candidate.salt}
                  </p>
                  <h2 className="mt-0.5 text-2xl font-extrabold" style={{ color: "var(--tone)" }}>
                    {report.verdict.title}
                  </h2>
                  <p className="mt-1.5 text-sm leading-relaxed">{report.verdict.text}</p>
                </div>
                <span className="chip">Confidence: {report.confidence}</span>
              </div>

              <div className="mt-6 grid gap-3 sm:grid-cols-2">
                <div className="well p-4">
                  <p className="text-xs font-semibold text-muted">Safety score</p>
                  <p className="mt-1 flex items-center gap-2 text-xl font-extrabold">
                    {report.score.before}
                    <ArrowRight size={16} className="text-muted" />
                    <AnimatedNumber value={report.score.after} />
                    <Change value={report.score.change} upIsWorse={false} />
                  </p>
                </div>
                <div className="well p-4">
                  <p className="text-xs font-semibold text-muted">Organ load</p>
                  <ul className="mt-2 space-y-1.5">
                    {report.organs.map((organ) => (
                      <li key={organ.key} className="flex items-center justify-between gap-2 text-sm">
                        <span className="font-semibold">{organ.label}</span>
                        <span className="flex items-center gap-2 text-muted">
                          {organ.before}% to {organ.after}%
                          <Change value={organ.change} />
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

              {report.alerts.length > 0 && (
                <>
                  <h3 className="mt-6 text-base font-extrabold">Why</h3>
                  <motion.ul variants={container} initial="hidden" animate="show" className="mt-3 space-y-3">
                    {report.alerts.map((alert) => (
                      <AlertItem key={alert.id} alert={alert} />
                    ))}
                  </motion.ul>
                </>
              )}

              {report.alternatives.length > 0 && (
                <div className="mt-6">
                  <h3 className="text-base font-extrabold">Ask your doctor about these</h3>
                  <p className="mt-1 text-xs text-muted">Same type of medicine, with no warnings for this patient. Only a doctor can change a medicine.</p>
                  <div className="mt-3 flex flex-wrap gap-2">
                    {report.alternatives.map((option) => (
                      <button key={option.brand_id} type="button" onClick={() => run(option.brand_id)} className="chip cursor-pointer">
                        Check {option.brand} ({option.salt})
                      </button>
                    ))}
                  </div>
                </div>
              )}

              <div className="mt-6 flex flex-wrap items-center gap-3">
                <Link to="/medicines" className="btn-accent">
                  Go to My Medicines to add it
                </Link>
                <span className="text-xs text-muted">This is a safety helper, not medical advice.</span>
              </div>
            </GlassCard>
          )}
        </div>
      </div>
    </motion.div>
  );
}
