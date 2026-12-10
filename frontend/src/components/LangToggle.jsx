const OPTIONS = [
  { key: "en", label: "English" },
  { key: "ur", label: "اردو" },
  { key: "ro", label: "Roman Urdu" },
];

export default function LangToggle({ value, onChange }) {
  return (
    <div role="group" aria-label="Explanation language" className="flex flex-wrap gap-2">
      {OPTIONS.map((option) => (
        <button
          key={option.key}
          type="button"
          onClick={() => onChange(option.key)}
          aria-pressed={value === option.key}
          className={`chip cursor-pointer ${value === option.key ? "!border-accent !text-accent" : ""}`}
        >
          {option.label}
        </button>
      ))}
    </div>
  );
}

export function textProps(lang) {
  return lang === "ur" ? { lang: "ur", dir: "rtl", className: "font-urdu leading-[2.1]" } : { lang: lang === "ro" ? "ur-Latn" : "en" };
}
