import { motion } from "framer-motion";
import { FileUp, FlaskConical, LoaderCircle, Plus, RefreshCw, Trash2, WifiOff } from "lucide-react";
import { useRef, useState } from "react";
import { Bar, BarChart, Cell, CartesianGrid, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import AlertItem from "../components/AlertItem.jsx";
import GlassCard from "../components/GlassCard.jsx";
import LabGauge from "../components/LabGauge.jsx";
import { useLanguage } from "../lib/language.jsx";
import { textProps } from "../lib/textProps.js";
import { container, item } from "../components/motion.js";
import { deleteLab, fetchLabCatalog, fetchLabs, fetchOverview, parseLabReport, saveLabs } from "../lib/api.js";
import { useFetch } from "../lib/hooks.js";

const UNITS = ["mg/dL", "g/dL", "g/L", "mg/L", "µg/dL", "µg/L", "ng/mL", "ng/dL", "pg/mL", "pg", "fL", "mmol/L", "µmol/L", "mEq/L", "U/L", "IU/L", "IU/mL", "µIU/mL", "x10³/µL", "x10⁶/µL", "/cmm", "%", "sec", "mm/hr", "ratio", "Other"];
const EMPTY_CUSTOM = { name: "", value: "", unit: "mg/dL", ref_low: "", ref_high: "" };

const STATUS_TONE = { normal: "ok", high: "danger", low: "warn" };
const STATUS_WORD = { normal: "Normal", high: "High", low: "Low" };

function deviation(result) {
  if (result.status === "high" && result.ref_high) return Math.round(((result.value - result.ref_high) / result.ref_high) * 100);
  if (result.status === "low" && result.ref_low) return -Math.round(((result.ref_low - result.value) / result.ref_low) * 100);
  return 0;
}

function loadAll() {
  return Promise.all([fetchLabs(), fetchOverview(), fetchLabCatalog()]).then(([labs, overview, catalog]) => ({
    labs,
    alerts: overview.alerts.filter((alert) => alert.kind === "lab"),
    catalog,
  }));
}

function groupByMedicine(alerts) {
  const groups = new Map();
  alerts.forEach((alert) => {
    const key = alert.medicines.join(" + ");
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(alert);
  });
  return [...groups.entries()];
}

function ChartTip({ active, payload }) {
  if (!active || !payload || !payload.length) return null;
  const row = payload[0].payload;
  return (
    <div className="glass-card px-3 py-2 text-xs">
      <p className="font-bold">{row.name}</p>
      <p className="text-muted">
        {row.value} {row.unit}, {row.percent > 0 ? `${row.percent}% above` : `${Math.abs(row.percent)}% below`} the normal range
      </p>
    </div>
  );
}

function Review({ rows, setRows, catalog, onSave, saving, takenOn, setTakenOn }) {
  const [adding, setAdding] = useState("");
  const [focused, setFocused] = useState(false);
  const [custom, setCustom] = useState(EMPTY_CUSTOM);
  const [customOpen, setCustomOpen] = useState(false);
  const [customError, setCustomError] = useState("");

  function setField(field, value) {
    setCustom((current) => ({ ...current, [field]: value }));
  }

  function addCustom() {
    const name = custom.name.replace(/\s+/g, " ").trim();
    const low = custom.ref_low === "" ? null : Number(custom.ref_low);
    const high = custom.ref_high === "" ? null : Number(custom.ref_high);
    if (name.length < 2) return setCustomError("Type the test name.");
    if (custom.value === "" || Number.isNaN(Number(custom.value))) return setCustomError("Type the result as a number.");
    if (low === null || high === null || Number.isNaN(low) || Number.isNaN(high)) return setCustomError("Type both the minimum and the maximum of the reference range.");
    if (low >= high) return setCustomError("The minimum must be smaller than the maximum.");
    const key = `custom:${name}`;
    if (rows.some((row) => row.test.toLowerCase() === key.toLowerCase())) return setCustomError("This test is already in the list.");
    setRows((current) => [...current, { test: key, name, value: custom.value, unit: custom.unit === "Other" ? "" : custom.unit, ref_low: low, ref_high: high, needs_confirmation: false, confidence: 1, custom: true }]);
    setCustom(EMPTY_CUSTOM);
    setCustomError("");
    setCustomOpen(false);
  }

  function change(index, field, value) {
    setRows((current) => current.map((row, position) => (position === index ? { ...row, [field]: value, needs_confirmation: false } : row)));
  }

  function addRow(entry) {
    if (!entry || rows.some((row) => row.test === entry.key)) return;
    setRows((current) => [...current, { test: entry.key, name: entry.name, value: "", unit: entry.unit, ref_low: null, ref_high: null, needs_confirmation: false, confidence: 1 }]);
    setAdding("");
    setFocused(false);
  }

  const query = adding.trim().toLowerCase();
  const matches = catalog
    .filter((test) => !rows.some((row) => row.test === test.key))
    .filter((test) => !query || `${test.name} ${test.name_ro} ${test.key.replace(/_/g, " ")}`.toLowerCase().includes(query) || test.name_ur.includes(query))
    .slice(0, 12);

  function startCustom() {
    setCustom((current) => ({ ...current, name: adding.trim() }));
    setCustomOpen(true);
    setAdding("");
    setFocused(false);
  }

  const ready = rows.length > 0 && rows.every((row) => row.value !== "" && !Number.isNaN(Number(row.value)));

  return (
    <div className="mt-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h3 className="text-base font-extrabold">Check what was read</h3>
        <label className="flex items-center gap-2 text-xs font-semibold text-muted">
          Report date
          <input type="date" value={takenOn} onChange={(event) => setTakenOn(event.target.value)} className="well bg-transparent px-3 py-1.5 text-sm text-ink outline-none" />
        </label>
      </div>
      {rows.some((row) => row.needs_confirmation) && (
        <p className="mt-2 text-xs font-semibold text-warn">Some values are marked Please confirm. Check them against the report before saving.</p>
      )}
      <ul className="mt-3 space-y-2">
        {rows.map((row, index) => (
          <li key={row.test} className={`well flex flex-wrap items-center gap-3 px-4 py-3 ${row.needs_confirmation ? "ring-1 ring-warn" : ""}`}>
            <span className="min-w-[8rem] flex-1 text-sm font-bold">
              {row.name}
              {row.custom && <span className="block text-xs font-medium text-muted">Normal {row.ref_low} to {row.ref_high}</span>}
              {row.needs_confirmation && <span className="block text-xs font-semibold text-warn">Please confirm</span>}
            </span>
            <input
              inputMode="decimal"
              value={row.value}
              onChange={(event) => change(index, "value", event.target.value)}
              aria-label={`${row.name} value`}
              className="well w-24 bg-transparent px-3 py-2 text-sm font-semibold text-ink outline-none"
            />
            <span className="w-16 text-xs text-muted">{row.unit}</span>
            <button type="button" onClick={() => setRows((current) => current.filter((_, position) => position !== index))} aria-label={`Remove ${row.name}`} className="chip cursor-pointer">
              <Trash2 size={13} />
            </button>
          </li>
        ))}
      </ul>
      <div className="relative mt-3">
        <input
          value={adding}
          onChange={(event) => setAdding(event.target.value)}
          onFocus={() => setFocused(true)}
          onBlur={() => setTimeout(() => setFocused(false), 150)}
          onKeyDown={(event) => {
            if (event.key === "Enter") {
              event.preventDefault();
              if (matches.length > 0) addRow(matches[0]);
              else if (adding.trim()) startCustom();
            }
          }}
          placeholder="Search a test by name to add it"
          aria-label="Search a test to add"
          autoComplete="off"
          className="well w-full bg-transparent px-4 py-2.5 text-sm text-ink outline-none"
        />
        {focused && (
          <ul className="well mt-2 max-h-64 overflow-y-auto p-1.5 text-sm">
            {matches.map((test) => (
              <li key={test.key}>
                <button type="button" onMouseDown={(event) => event.preventDefault()} onClick={() => addRow(test)} className="flex w-full cursor-pointer items-center justify-between gap-3 rounded-lg px-3 py-2 text-left hover:bg-[var(--chip)]">
                  <span className="font-semibold">{test.name}</span>
                  <span className="text-xs text-muted">{test.unit}</span>
                </button>
              </li>
            ))}
            {matches.length === 0 && <li className="px-3 py-2 text-xs text-muted">No test with this name in the list.</li>}
            {adding.trim() && (
              <li>
                <button type="button" onMouseDown={(event) => event.preventDefault()} onClick={startCustom} className="flex w-full cursor-pointer items-center gap-2 rounded-lg px-3 py-2 text-left font-bold text-accent hover:bg-[var(--chip)]">
                  <Plus size={13} />
                  Add "{adding.trim()}" as a new test
                </button>
              </li>
            )}
          </ul>
        )}
      </div>
      <button type="button" onClick={() => setCustomOpen((open) => !open)} className="chip mt-3 cursor-pointer">
        <Plus size={13} />
        {customOpen ? "Close" : "Test not in the list? Add it yourself"}
      </button>
      {customOpen && (
        <div className="well mt-3 grid gap-3 p-4 sm:grid-cols-2">
          <label className="text-xs font-semibold text-muted sm:col-span-2">
            Test name
            <input value={custom.name} maxLength={60} onChange={(event) => setField("name", event.target.value)} placeholder="For example Vitamin K2" className="well mt-1 w-full bg-transparent px-3 py-2 text-sm text-ink outline-none" />
          </label>
          <label className="text-xs font-semibold text-muted">
            Result
            <input inputMode="decimal" value={custom.value} onChange={(event) => setField("value", event.target.value)} className="well mt-1 w-full bg-transparent px-3 py-2 text-sm text-ink outline-none" />
          </label>
          <label className="text-xs font-semibold text-muted">
            Unit
            <select value={custom.unit} onChange={(event) => setField("unit", event.target.value)} className="well mt-1 w-full bg-transparent px-3 py-2 text-sm text-ink outline-none">
              {UNITS.map((unit) => (
                <option key={unit} value={unit}>
                  {unit}
                </option>
              ))}
            </select>
          </label>
          <label className="text-xs font-semibold text-muted">
            Reference minimum
            <input inputMode="decimal" value={custom.ref_low} onChange={(event) => setField("ref_low", event.target.value)} className="well mt-1 w-full bg-transparent px-3 py-2 text-sm text-ink outline-none" />
          </label>
          <label className="text-xs font-semibold text-muted">
            Reference maximum
            <input inputMode="decimal" value={custom.ref_high} onChange={(event) => setField("ref_high", event.target.value)} className="well mt-1 w-full bg-transparent px-3 py-2 text-sm text-ink outline-none" />
          </label>
          {customError && <p className="text-xs font-semibold text-danger sm:col-span-2">{customError}</p>}
          <button type="button" onClick={addCustom} className="btn-accent cursor-pointer justify-center sm:col-span-2">
            Add to the list
          </button>
        </div>
      )}
      <button type="button" onClick={onSave} disabled={!ready || saving} className="btn-accent mt-5 w-full cursor-pointer justify-center disabled:opacity-50">
        {saving ? "Saving" : "Save results"}
      </button>
    </div>
  );
}

export default function Labs() {
  const { data, error, loading, reload } = useFetch(loadAll);
  const { lang } = useLanguage();
  const [rows, setRows] = useState(null);
  const [takenOn, setTakenOn] = useState(() => new Date().toISOString().slice(0, 10));
  const [reading, setReading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const [problem, setProblem] = useState("");
  const [dragging, setDragging] = useState(false);
  const picker = useRef(null);

  if (loading && !data) {
    return (
      <div aria-busy="true" aria-label="Loading lab reports">
        <div className="skeleton mb-6 h-20 w-full max-w-md" />
        <div className="grid gap-4 lg:grid-cols-12">
          <div className="skeleton h-96 lg:col-span-5" />
          <div className="skeleton h-96 lg:col-span-7" />
        </div>
      </div>
    );
  }
  if (error || !data) {
    return (
      <GlassCard className="mx-auto mt-10 max-w-xl p-8 text-center">
        <span className="icon-orb tone-danger mx-auto">
          <WifiOff size={22} />
        </span>
        <h2 className="mt-4 text-xl font-extrabold">The local engine is not reachable</h2>
        <p className="mt-2 text-sm text-muted">Start the project with docker compose up and try again.</p>
        <button type="button" onClick={reload} className="btn-accent mt-6 cursor-pointer">
          <RefreshCw size={16} />
          Try again
        </button>
      </GlassCard>
    );
  }

  const { labs, alerts, catalog } = data;
  const { results, summary } = labs;
  const flagged = results.filter((result) => result.status !== "normal");
  const chartRows = flagged
    .map((result) => ({ name: result.name, value: result.value, unit: result.unit, status: result.status, percent: deviation(result) }))
    .sort((a, b) => b.percent - a.percent);

  async function handleFile(file) {
    if (!file) return;
    setReading(true);
    setProblem("");
    setMessage("");
    try {
      const parsed = await parseLabReport(file);
      if (parsed.rows.length === 0) {
        setProblem("No lab values were found. Try a clearer photo, or add the tests by hand below.");
        setRows([]);
      } else {
        setRows(parsed.rows.map((row) => ({ ...row, value: String(row.value) })));
      }
    } catch (failure) {
      setProblem(failure.message);
    } finally {
      setReading(false);
    }
  }

  async function save() {
    setSaving(true);
    setProblem("");
    try {
      await saveLabs(
        rows.map((row) => ({ test: row.test, value: Number(row.value), unit: row.unit, ref_low: row.ref_low, ref_high: row.ref_high })),
        takenOn
      );
      setRows(null);
      setMessage("Results saved. Warnings and the safety score were updated.");
      reload();
    } catch (failure) {
      setProblem(failure.message);
    } finally {
      setSaving(false);
    }
  }

  async function remove(test) {
    try {
      await deleteLab(test);
      reload();
    } catch (failure) {
      setProblem(failure.message);
    }
  }

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-6 flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">Lab Reports</h1>
          <p className="mt-1.5 text-sm text-muted">Upload a report, see what is high or low, and read it in simple Urdu.</p>
        </div>
      </motion.div>

      {message && (
        <p role="status" className="glass-card tone-ok mb-4 p-4 text-sm font-semibold">
          {message}
        </p>
      )}
      {problem && <p className="mb-4 text-sm font-semibold text-danger">{problem}</p>}

      <div className="grid gap-4 lg:grid-cols-12">
        <GlassCard className="p-6 lg:col-span-5">
          <h2 className="text-lg font-extrabold">Add a report</h2>
          <p className="mt-1 text-sm text-muted">A photo or a PDF. It is read on this computer only.</p>

          <input
            ref={picker}
            type="file"
            accept="image/*,application/pdf"
            className="sr-only"
            tabIndex={-1}
            aria-label="Choose a lab report"
            onChange={(event) => {
              handleFile(event.target.files && event.target.files[0]);
              event.target.value = "";
            }}
          />
          <button
            type="button"
            onClick={() => picker.current && picker.current.click()}
            onDragOver={(event) => {
              event.preventDefault();
              setDragging(true);
            }}
            onDragLeave={() => setDragging(false)}
            onDrop={(event) => {
              event.preventDefault();
              setDragging(false);
              handleFile(event.dataTransfer.files && event.dataTransfer.files[0]);
            }}
            disabled={reading}
            className={`well mt-4 flex w-full cursor-pointer flex-col items-center gap-2 border border-dashed px-4 py-8 text-sm font-semibold ${dragging ? "!border-accent text-accent" : "text-muted"}`}
          >
            {reading ? <LoaderCircle size={24} className="animate-spin" /> : <FileUp size={24} />}
            {reading ? "Reading the report" : "Choose or drop a report here"}
          </button>

          {rows === null && !reading && (
            <button type="button" onClick={() => setRows([])} className="chip mt-3 cursor-pointer">
              <Plus size={13} />
              Enter values by hand
            </button>
          )}

          {rows !== null && <Review rows={rows} setRows={setRows} catalog={catalog} onSave={save} saving={saving} takenOn={takenOn} setTakenOn={setTakenOn} />}
        </GlassCard>

        <GlassCard className="p-6 lg:col-span-7">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-lg font-extrabold">High and low values</h2>
            <span className="chip">{flagged.length} outside the normal range</span>
          </div>
          {results.length === 0 ? (
            <p className="well mt-4 p-5 text-sm text-muted">No lab results yet. Add a report to see them here.</p>
          ) : (
            <>
              <p {...textProps(lang)} className={`${textProps(lang).className || ""} mt-3 text-sm leading-relaxed text-muted`}>
                {summary[lang]}
              </p>
              {chartRows.length > 0 && (
                <div className="mt-4 h-72" role="img" aria-label="Bar chart of lab values above or below the normal range">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={chartRows} layout="vertical" margin={{ left: 8, right: 16 }}>
                      <CartesianGrid horizontal={false} stroke="var(--line)" />
                      <XAxis type="number" unit="%" tick={{ fill: "var(--muted)", fontSize: 11 }} stroke="var(--line)" label={{ value: "% above or below normal", position: "insideBottom", offset: -4, fill: "var(--muted)", fontSize: 11 }} height={42} />
                      <YAxis type="category" dataKey="name" width={110} tick={{ fill: "var(--ink)", fontSize: 12 }} stroke="var(--line)" />
                      <ReferenceLine x={0} stroke="var(--muted)" />
                      <Tooltip content={<ChartTip />} cursor={{ fill: "var(--chip)" }} />
                      <Bar dataKey="percent" radius={6} animationDuration={900}>
                        {chartRows.map((row) => (
                          <Cell key={row.name} fill={row.status === "high" ? "var(--danger)" : "var(--warn)"} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </>
          )}
        </GlassCard>

        {results.length > 0 && (
          <GlassCard className="p-6 lg:col-span-12">
            <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-lg font-extrabold">All results</h2>
              <span className="text-sm text-muted">Report date {results[0].taken_on || "not set"}</span>
            </div>
            <ul className="grid gap-3 lg:grid-cols-2">
              {results.map((result) => (
                <li key={result.test} className={`well p-4 tone-${STATUS_TONE[result.status]}`}>
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-sm font-bold">
                      {lang === "ur" ? <span lang="ur" dir="rtl" className="font-urdu">{result.name_ur}</span> : lang === "ro" ? result.name_ro : result.name}
                    </span>
                    <span className="flex items-center gap-2">
                      <span className="text-sm font-extrabold">
                        {result.value} <span className="text-xs font-medium text-muted">{result.unit}</span>
                      </span>
                      <span className="chip" style={{ color: "var(--tone)" }}>
                        {STATUS_WORD[result.status]}
                      </span>
                      <button type="button" onClick={() => remove(result.test)} aria-label={`Delete ${result.name}`} className="chip cursor-pointer">
                        <Trash2 size={13} />
                      </button>
                    </span>
                  </div>
                  <div className="mt-3">
                    <LabGauge gauge={result.gauge} status={result.status} />
                    <p className="mt-1.5 text-xs text-muted">
                      Normal {result.ref_low ?? "-"} to {result.ref_high ?? "-"} {result.unit}
                    </p>
                  </div>
                  {result.status !== "normal" && (
                    <p {...textProps(lang)} className={`${textProps(lang).className || ""} mt-2 text-sm leading-relaxed`}>
                      {result.explanation[lang]}
                    </p>
                  )}
                </li>
              ))}
            </ul>
          </GlassCard>
        )}

        <GlassCard className="p-6 lg:col-span-12">
          <div className="mb-4 flex flex-wrap items-center gap-3">
            <span className="icon-orb !h-9 !w-9 !rounded-xl">
              <FlaskConical size={18} />
            </span>
            <div>
              <h2 className="text-lg font-extrabold">Lab and medicine warnings</h2>
              <p className="text-sm text-muted">Medicines that do not suit your latest lab results.</p>
            </div>
          </div>
          {alerts.length === 0 ? (
            <p className="well p-5 text-sm text-muted">No lab and medicine clashes found.</p>
          ) : (
            <div className="space-y-5">
              {groupByMedicine(alerts).map(([name, rows]) => (
                <div key={name}>
                  <p className="mb-2 text-sm font-extrabold">{name}</p>
                  <motion.ul variants={container} className={`grid gap-3 ${rows.length > 1 ? "lg:grid-cols-2" : ""}`}>
                    {rows.map((alert) => (
                      <AlertItem key={alert.id} alert={alert} />
                    ))}
                  </motion.ul>
                </div>
              ))}
            </div>
          )}
        </GlassCard>
      </div>
    </motion.div>
  );
}
