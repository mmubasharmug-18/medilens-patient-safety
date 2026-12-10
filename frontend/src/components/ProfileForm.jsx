import { Plus } from "lucide-react";
import { useState } from "react";

function splitList(text) {
  return text
    .split(",")
    .map((entry) => entry.trim())
    .filter(Boolean);
}

const EMPTY = { name: "", age: "", sex: "Male", conditions: "", allergies: "" };

export default function ProfileForm({ initial = EMPTY, submitLabel = "Add profile", idPrefix = "p", onSubmit, onCancel }) {
  const [form, setForm] = useState(initial);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  function set(field, value) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  async function submit(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      await onSubmit({
        name: form.name,
        age: Number(form.age),
        sex: form.sex,
        conditions: splitList(form.conditions),
        allergies: splitList(form.allergies),
      });
      if (initial === EMPTY) setForm(EMPTY);
    } catch (failure) {
      setError(failure.message);
    } finally {
      setSaving(false);
    }
  }

  const field = "well mt-1.5 w-full bg-transparent px-4 py-2.5 text-sm font-medium text-ink outline-none";

  return (
    <form onSubmit={submit} className="mt-4 space-y-3">
      <div className="grid gap-3 sm:grid-cols-3">
        <div className="sm:col-span-1">
          <label htmlFor={`${idPrefix}-name`} className="text-[13px] font-semibold text-muted">
            Name
          </label>
          <input id={`${idPrefix}-name`} value={form.name} onChange={(event) => set("name", event.target.value)} maxLength={60} required className={field} />
        </div>
        <div>
          <label htmlFor={`${idPrefix}-age`} className="text-[13px] font-semibold text-muted">
            Age
          </label>
          <input id={`${idPrefix}-age`} type="number" min="0" max="120" value={form.age} onChange={(event) => set("age", event.target.value)} required className={field} />
        </div>
        <div>
          <label htmlFor={`${idPrefix}-sex`} className="text-[13px] font-semibold text-muted">
            Sex
          </label>
          <select id={`${idPrefix}-sex`} value={form.sex} onChange={(event) => set("sex", event.target.value)} className={field}>
            <option>Male</option>
            <option>Female</option>
          </select>
        </div>
      </div>
      <div>
        <label htmlFor={`${idPrefix}-cond`} className="text-[13px] font-semibold text-muted">
          Conditions, separated by commas
        </label>
        <input id={`${idPrefix}-cond`} value={form.conditions} onChange={(event) => set("conditions", event.target.value)} placeholder="Asthma, High blood pressure" className={field} />
      </div>
      <div>
        <label htmlFor={`${idPrefix}-all`} className="text-[13px] font-semibold text-muted">
          Allergies, separated by commas
        </label>
        <input id={`${idPrefix}-all`} value={form.allergies} onChange={(event) => set("allergies", event.target.value)} placeholder="Penicillin" className={field} />
      </div>
      <button type="submit" disabled={saving || !form.name.trim() || form.age === ""} className="btn-accent cursor-pointer disabled:opacity-50">
        {submitLabel === "Add profile" && <Plus size={16} />}
        {saving ? "Saving" : submitLabel}
      </button>
      {onCancel && (
        <button type="button" onClick={onCancel} className="chip ml-2 cursor-pointer">
          Cancel
        </button>
      )}
      {error && <p className="text-sm font-semibold text-danger">{error}</p>}
    </form>
  );
}
