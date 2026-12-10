export const fieldClass = "well mt-1.5 w-full bg-transparent px-4 py-2.5 text-sm font-medium text-ink outline-none";

export function Field({ id, label, hint, children }) {
  return (
    <div>
      <label htmlFor={id} className="text-[13px] font-semibold text-muted">
        {label}
      </label>
      {children}
      {hint && <p className="mt-1 text-xs text-muted">{hint}</p>}
    </div>
  );
}

export function TextField({ id, label, hint, type = "text", value, onChange, autoComplete, required = true, maxLength = 128 }) {
  return (
    <Field id={id} label={label} hint={hint}>
      <input
        id={id}
        type={type}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        autoComplete={autoComplete}
        required={required}
        maxLength={maxLength}
        className={fieldClass}
      />
    </Field>
  );
}

export function Tabs({ tabs, value, onChange, label }) {
  return (
    <div role="tablist" aria-label={label} className="flex flex-wrap gap-2">
      {tabs.map((tab) => (
        <button
          key={tab.key}
          type="button"
          role="tab"
          aria-selected={value === tab.key}
          onClick={() => onChange(tab.key)}
          className={`chip cursor-pointer ${value === tab.key ? "!border-accent !text-accent" : ""}`}
        >
          {tab.icon && <tab.icon size={14} />}
          {tab.label}
        </button>
      ))}
    </div>
  );
}

export function Message({ tone = "danger", children }) {
  if (!children) return null;
  return (
    <p role={tone === "danger" ? "alert" : "status"} className={`tone-${tone} well px-4 py-2.5 text-sm font-semibold`}>
      {children}
    </p>
  );
}

export function Switch({ checked, onChange, label }) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      aria-label={label}
      onClick={() => onChange(!checked)}
      className={`relative h-7 w-12 shrink-0 cursor-pointer rounded-full border ${checked ? "border-accent" : "border-[var(--line)]"}`}
      style={{ background: checked ? "var(--accent)" : "var(--track)" }}
    >
      <span
        className="absolute top-0.5 h-5 w-5 rounded-full bg-white shadow transition-all"
        style={{ left: checked ? "1.45rem" : "0.2rem" }}
      />
    </button>
  );
}

export function formatStamp(value) {
  if (!value) return "Never";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString(undefined, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
}

export function formatBytes(bytes) {
  if (bytes === null || bytes === undefined) return "n/a";
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
  if (bytes < 1024 * 1024 * 1024) return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  return `${(bytes / (1024 * 1024 * 1024)).toFixed(1)} GB`;
}
