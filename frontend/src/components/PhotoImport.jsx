import { Camera, FileText, LoaderCircle } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { fetchPillStatus, identifyPill, readPrescription } from "../lib/api.js";

function confidenceWord(value) {
  return value >= 0.85 ? "High" : value >= 0.6 ? "Medium" : "Low";
}

export default function PhotoImport({ onPick }) {
  const [mode, setMode] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [status, setStatus] = useState(null);
  const [used, setUsed] = useState([]);
  const fileInput = useRef(null);

  useEffect(() => {
    fetchPillStatus()
      .then(setStatus)
      .catch(() => setStatus(null));
  }, []);

  function start(kind) {
    setMode(kind);
    setResult(null);
    setUsed([]);
    setError("");
    if (fileInput.current) {
      fileInput.current.value = "";
      fileInput.current.click();
    }
  }

  async function handleFile(event) {
    const file = event.target.files && event.target.files[0];
    if (!file) return;
    setBusy(true);
    setError("");
    setResult(null);
    setUsed([]);
    try {
      setResult(mode === "pill" ? await identifyPill(file) : await readPrescription(file));
    } catch (failure) {
      setError(failure.message);
    } finally {
      setBusy(false);
    }
  }

  const allCandidates = result ? (mode === "pill" ? result.text_matches : result.candidates) || [] : [];
  const candidates = allCandidates.filter((candidate, index) => !used.includes(`${candidate.brand_id}-${index}`));
  const allUsed = allCandidates.length > 0 && candidates.length === 0;

  function pick(candidate) {
    const index = allCandidates.indexOf(candidate);
    setUsed((current) => [...current, `${candidate.brand_id}-${index}`]);
    onPick(candidate);
  }
  const guesses = result && mode === "pill" ? result.predictions : [];

  return (
    <div className="mt-6">
      <input ref={fileInput} type="file" accept="image/*" onChange={handleFile} className="sr-only" aria-label="Choose a photo" tabIndex={-1} />
      <div className="grid gap-2 sm:grid-cols-2">
        <button type="button" onClick={() => start("pill")} disabled={busy} className="well flex cursor-pointer items-center gap-2.5 px-4 py-3 text-left text-sm font-semibold transition-transform hover:-translate-y-0.5 disabled:opacity-60">
          <Camera size={17} className="text-accent" />
          <span>
            Pill photo
            <span className="block text-[11px] font-medium text-muted">
              {status && !status.model_available ? "Model not installed, reads text only" : "Identify a pill"}
            </span>
          </span>
        </button>
        <button type="button" onClick={() => start("prescription")} disabled={busy} className="well flex cursor-pointer items-center gap-2.5 px-4 py-3 text-left text-sm font-semibold transition-transform hover:-translate-y-0.5 disabled:opacity-60">
          <FileText size={17} className="text-accent" />
          <span>
            Prescription photo
            <span className="block text-[11px] font-medium text-muted">Read medicines from a photo</span>
          </span>
        </button>
      </div>

      {busy && (
        <p className="mt-3 flex items-center gap-2 text-sm text-muted" role="status">
          <LoaderCircle size={15} className="animate-spin" />
          Reading the photo
        </p>
      )}
      {error && <p className="mt-3 text-sm font-semibold text-danger">{error}</p>}

      {result && mode === "pill" && !result.model_available && (
        <p className="well mt-3 p-3 text-xs leading-relaxed text-muted">
          The pill model is not installed yet, so only printed text on the pill or strip was read. See docs/PILL_MODEL.md.
        </p>
      )}

      {guesses.length > 0 && (
        <div className="mt-3">
          <p className="text-[13px] font-semibold text-muted">Model guesses</p>
          <ul className="mt-1.5 space-y-2">
            {guesses.map((guess) => (
              <li key={guess.label} className="well px-4 py-3 text-sm">
                <span className="font-bold">{guess.label}</span>
                <span className="ml-2 text-xs text-muted">
                  {Math.round(guess.probability * 100)}% sure
                </span>
                <div className="mt-2 flex flex-wrap gap-2">
                  {guess.matches.slice(0, 3).map((drug) => (
                    <button key={drug.brand_id} type="button" onClick={() => onPick(drug)} className="chip cursor-pointer">
                      Use {drug.brand} {drug.strength}
                    </button>
                  ))}
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}

      {result && candidates.length > 0 && (
        <div className="mt-3">
          {result.needs_confirmation !== false && mode === "pill" && (
            <p className="mb-2 text-xs font-semibold text-warn">Not sure about this result. Please confirm before adding.</p>
          )}
          <p className="text-[13px] font-semibold text-muted">{mode === "pill" ? "Read from the photo" : "Found in the prescription"}</p>
          <ul className="mt-1.5 space-y-2">
            {candidates.map((candidate) => (
              <li key={`${candidate.brand_id}-${allCandidates.indexOf(candidate)}`} className="well flex flex-wrap items-center justify-between gap-3 px-4 py-3">
                <span className="min-w-0 text-sm">
                  <span className="font-bold">
                    {candidate.brand} {candidate.strength}
                  </span>
                  <span className="block text-xs text-muted">
                    {candidate.salt}. {candidate.frequency}
                    {candidate.duration_days ? `, ${candidate.duration_days} days` : ""}
                  </span>
                  <span className={`mt-1 inline-block text-xs font-semibold ${candidate.needs_confirmation ? "text-warn" : "text-ok"}`}>
                    {candidate.needs_confirmation ? "Please confirm. " : ""}Confidence: {confidenceWord(candidate.confidence)}
                  </span>
                </span>
                <button type="button" onClick={() => pick(candidate)} className="chip cursor-pointer !border-accent !text-accent">
                  Use this
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      {allUsed && mode === "prescription" && (
        <p className="mt-3 text-sm font-semibold text-ok">All medicines from this prescription are added.</p>
      )}

      {result && !busy && candidates.length === 0 && !allUsed && guesses.length === 0 && (
        <p className="mt-3 text-sm text-muted">No medicine could be found in this photo. Try a clearer, brighter photo or type the name.</p>
      )}

      {result && mode === "prescription" && result.unmatched && result.unmatched.length > 0 && (
        <div className="mt-3">
          <p className="text-[13px] font-semibold text-muted">Lines that could not be matched</p>
          <ul className="mt-1.5 space-y-1 text-xs text-muted">
            {result.unmatched.map((line, index) => (
              <li key={index}>{typeof line === "string" ? line : line.line || line.text}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
