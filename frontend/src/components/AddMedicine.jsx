import { Plus, Search } from "lucide-react";
import { useEffect, useState } from "react";
import { addMedicine, matchDrugs } from "../lib/api.js";
import { FREQUENCIES } from "../lib/frequencies.js";
import GlassCard from "./GlassCard.jsx";
import PhotoImport from "./PhotoImport.jsx";

export default function AddMedicine({ onAdded }) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [fuzzy, setFuzzy] = useState(false);
  const [searching, setSearching] = useState(false);
  const [selected, setSelected] = useState(null);
  const [dose, setDose] = useState("");
  const [frequencyIndex, setFrequencyIndex] = useState(0);
  const [times, setTimes] = useState(FREQUENCIES[0].times);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const text = query.trim();
    if (text.length < 2 || selected) {
      setResults([]);
      setSearching(false);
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
  }, [query, selected]);

  function choose(drug) {
    setSelected(drug);
    setQuery(`${drug.brand} ${drug.strength}`);
    setDose(drug.strength);
    setResults([]);
    setError("");
  }

  function pickFromPhoto(entry) {
    choose({ ...entry, drug_class: entry.drug_class || "" });
    if (entry.dose) setDose(entry.dose);
    const index = FREQUENCIES.findIndex((option) => option.label === entry.frequency);
    if (index >= 0) {
      setFrequencyIndex(index);
      setTimes(entry.times && entry.times.length ? entry.times : FREQUENCIES[index].times);
    }
  }

  function clearSelection() {
    setSelected(null);
    setQuery("");
    setDose("");
  }

  function pickFrequency(index) {
    setFrequencyIndex(index);
    setTimes(FREQUENCIES[index].times);
  }

  function changeTime(index, value) {
    setTimes((current) => current.map((entry, position) => (position === index ? value : entry)));
  }

  async function submit(event) {
    event.preventDefault();
    if (!selected) return;
    setSaving(true);
    setError("");
    try {
      const result = await addMedicine({
        brand_id: selected.brand_id,
        dose: dose.trim(),
        frequency: FREQUENCIES[frequencyIndex].label,
        times: times.filter(Boolean),
      });
      onAdded(result);
      clearSelection();
      pickFrequency(0);
    } catch (failure) {
      setError(failure.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <GlassCard className="p-6">
      <h2 className="text-lg font-extrabold">Add a medicine</h2>
      <p className="mt-1 text-sm text-muted">Type a brand name or a salt name, or use a photo.</p>

      <form onSubmit={submit} className="mt-5">
        <label htmlFor="drug-search" className="sr-only">
          Medicine name
        </label>
        <div className="well flex items-center gap-3 px-4 py-3">
          <Search size={17} className="shrink-0 text-muted" />
          <input
            id="drug-search"
            value={query}
            onChange={(event) => {
              setQuery(event.target.value);
              if (selected) setSelected(null);
            }}
            placeholder="For example Panadol or ibuprofen"
            autoComplete="off"
            className="w-full bg-transparent text-sm font-medium text-ink outline-none placeholder:text-muted"
          />
        </div>

        {searching && <p className="mt-3 text-sm text-muted">Searching</p>}

        {!searching && !selected && query.trim().length >= 2 && results.length === 0 && (
          <p className="mt-3 text-sm text-muted">No match in the local drug database.</p>
        )}

        {results.length > 0 && (
          <div className="mt-3">
            {fuzzy && <p className="mb-2 text-xs font-semibold text-warn">No exact match. Did you mean one of these?</p>}
            <ul className="max-h-64 space-y-2 overflow-y-auto pr-1">
              {results.map((drug) => (
                <li key={drug.brand_id}>
                  <button
                    type="button"
                    onClick={() => choose(drug)}
                    className="well w-full cursor-pointer px-4 py-3 text-left transition-transform hover:-translate-y-0.5"
                  >
                    <span className="block text-sm font-bold">
                      {drug.brand} <span className="font-medium text-muted">{drug.strength}, {drug.form}</span>
                    </span>
                    <span className="block text-xs text-muted">
                      Contains {drug.salt}. {drug.drug_class}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )}

        {selected && (
          <div className="mt-5 space-y-4">
            <p className="text-sm text-muted">
              <span className="font-bold text-ink">{selected.brand}</span> contains{" "}
              <span className="font-bold text-ink">{selected.salt}</span>.
            </p>

            <div>
              <label htmlFor="dose" className="text-[13px] font-semibold text-muted">
                Dose
              </label>
              <input
                id="dose"
                value={dose}
                onChange={(event) => setDose(event.target.value)}
                maxLength={40}
                className="well mt-1.5 w-full bg-transparent px-4 py-3 text-sm font-medium text-ink outline-none"
              />
            </div>

            <div>
              <p className="text-[13px] font-semibold text-muted">How often</p>
              <div className="mt-1.5 flex flex-wrap gap-2">
                {FREQUENCIES.map((option, index) => (
                  <button
                    key={option.label}
                    type="button"
                    onClick={() => pickFrequency(index)}
                    aria-pressed={frequencyIndex === index}
                    className={`chip cursor-pointer ${frequencyIndex === index ? "!border-accent !text-accent" : ""}`}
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
                      onChange={(event) => changeTime(index, event.target.value)}
                      aria-label={`Dose time ${index + 1}`}
                      className="well bg-transparent px-3 py-2 text-sm font-semibold text-ink outline-none"
                    />
                  ))}
                </div>
              </div>
            )}

            <button type="submit" disabled={saving || !dose.trim()} className="btn-accent w-full cursor-pointer justify-center disabled:opacity-50">
              <Plus size={16} />
              {saving ? "Adding" : "Add medicine"}
            </button>
          </div>
        )}

        {error && <p className="mt-3 text-sm font-semibold text-danger">{error}</p>}
      </form>

      <PhotoImport onPick={pickFromPhoto} />
    </GlassCard>
  );
}
