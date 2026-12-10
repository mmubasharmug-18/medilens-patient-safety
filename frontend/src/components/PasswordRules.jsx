import { Check, X } from "lucide-react";

export const PASSWORD_RULES = [
  { key: "length", label: "At least 8 characters", test: (text) => text.length >= 8 },
  { key: "upper", label: "One capital letter", test: (text) => /[A-Z]/.test(text) },
  { key: "lower", label: "One small letter", test: (text) => /[a-z]/.test(text) },
  { key: "digit", label: "One digit", test: (text) => /[0-9]/.test(text) },
  { key: "special", label: "One special character", test: (text) => /[^A-Za-z0-9\s]/.test(text) },
  { key: "space", label: "No spaces", test: (text) => !/\s/.test(text) },
];

export const passwordIsStrong = (text) => PASSWORD_RULES.every((rule) => rule.test(text));

export default function PasswordRules({ value }) {
  const started = value.length > 0;
  const passed = (rule) => started && rule.test(value);
  const done = PASSWORD_RULES.filter(passed).length;
  return (
    <div className="well px-3.5 py-3" aria-live="polite">
      <div className="flex items-center justify-between text-xs font-bold">
        <span>Password rules</span>
        <span className={started && done === PASSWORD_RULES.length ? "text-ok" : "text-muted"}>
          {done} of {PASSWORD_RULES.length}
        </span>
      </div>
      <div className="mt-2 h-1 overflow-hidden rounded-full" style={{ background: "var(--track)" }}>
        <div className="h-full rounded-full transition-all duration-300" style={{ width: `${(done / PASSWORD_RULES.length) * 100}%`, background: done === PASSWORD_RULES.length ? "var(--ok)" : "var(--danger)" }} />
      </div>
      <ul className="mt-2.5 grid grid-cols-2 gap-x-3 gap-y-1">
        {PASSWORD_RULES.map((rule) => {
          const ok = passed(rule);
          const Icon = ok ? Check : X;
          const colour = ok ? "text-ok" : started ? "text-danger" : "text-muted";
          return (
            <li key={rule.key} className={`flex items-center gap-1.5 text-xs font-semibold ${colour}`}>
              <Icon size={13} strokeWidth={3} aria-hidden="true" />
              {rule.label}
            </li>
          );
        })}
      </ul>
    </div>
  );
}
