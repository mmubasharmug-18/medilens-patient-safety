export function textProps(lang) {
  return lang === "ur" ? { lang: "ur", dir: "rtl", className: "font-urdu leading-[2.1]" } : { lang: lang === "ro" ? "ur-Latn" : "en" };
}
