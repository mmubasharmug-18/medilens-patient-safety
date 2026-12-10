import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { EXTRA, PATTERNS, WORDS } from "./dictionary.js";

export const LANGUAGES = [
  { id: "en", label: "English", native: "English" },
  { id: "ur", label: "Urdu", native: "اردو" },
  { id: "ro", label: "Roman Urdu", native: "Roman Urdu" },
];

const STORAGE_KEY = "medilens-language";
const ATTRIBUTES = ["placeholder", "aria-label", "title", "alt"];
const SKIP_TAGS = new Set(["SCRIPT", "STYLE", "TEXTAREA", "CODE", "PRE"]);

function keyFor(userKey) {
  return userKey ? `${STORAGE_KEY}:${userKey}` : STORAGE_KEY;
}

function readStoredLanguage(userKey) {
  try {
    const saved = localStorage.getItem(keyFor(userKey));
    return LANGUAGES.some((item) => item.id === saved) ? saved : "en";
  } catch (error) {
    return "en";
  }
}

export function translate(text, lang) {
  if (lang === "en") return text;
  const index = lang === "ur" ? 0 : 1;
  const hit = WORDS[text] || WORDS[text.charAt(0).toUpperCase() + text.slice(1)] || EXTRA[text];
  if (hit) return hit[index];
  for (const [pattern, build] of PATTERNS) {
    const match = text.match(pattern);
    if (match) {
      const built = build(match);
      if (built) return built[lang];
    }
  }
  return null;
}

function translateWithSpace(raw, lang) {
  const trimmed = raw.trim();
  if (!trimmed) return null;
  const out = translate(trimmed, lang);
  if (out === null) return null;
  const lead = raw.slice(0, raw.indexOf(trimmed));
  const tail = raw.slice(raw.indexOf(trimmed) + trimmed.length);
  return lead + out + tail;
}

function skipped(node) {
  for (let el = node.parentElement; el; el = el.parentElement) {
    if (SKIP_TAGS.has(el.tagName) || el.hasAttribute("data-notranslate")) return true;
  }
  return false;
}

const textRecords = new WeakMap();
const attrRecords = new WeakMap();

function restoreText(node) {
  const record = textRecords.get(node);
  if (record && node.nodeValue === record.out) node.nodeValue = record.orig;
  textRecords.delete(node);
}

function originalOf(node) {
  const record = textRecords.get(node);
  return record && node.nodeValue === record.out ? record.orig : node.nodeValue;
}

function applyText(node, lang) {
  if (lang === "en") {
    restoreText(node);
    return;
  }
  if (skipped(node)) return;
  const original = originalOf(node);
  const out = translateWithSpace(original, lang);
  if (out === null) {
    textRecords.delete(node);
    return;
  }
  if (out !== node.nodeValue) node.nodeValue = out;
  textRecords.set(node, { orig: original, out });
}

function applyGroup(el, lang) {
  const nodes = Array.from(el.childNodes);
  if (nodes.length < 2 || nodes.some((node) => node.nodeType !== Node.TEXT_NODE)) return false;
  if (lang === "en") {
    nodes.forEach(restoreText);
    return true;
  }
  if (skipped(nodes[0])) return true;
  const origins = nodes.map(originalOf);
  const joined = origins.join("");
  const out = translateWithSpace(joined, lang);
  if (out === null) {
    nodes.forEach((node, index) => {
      if (node.nodeValue !== origins[index]) node.nodeValue = origins[index];
      textRecords.delete(node);
    });
    return true;
  }
  nodes.forEach((node, index) => {
    const value = index === 0 ? out : "";
    if (node.nodeValue !== value) node.nodeValue = value;
    textRecords.set(node, { orig: origins[index], out: value });
  });
  return true;
}

function applyAttributes(el, lang) {
  if (el.hasAttribute("data-notranslate")) return;
  let records = attrRecords.get(el);
  for (const name of ATTRIBUTES) {
    if (!el.hasAttribute(name)) continue;
    const current = el.getAttribute(name);
    const record = records?.[name];
    const original = record && current === record.out ? record.orig : current;
    if (lang === "en") {
      if (record && current === record.out) {
        el.setAttribute(name, original);
        if (name === "placeholder" && el.dataset.medilensDir) {
          el.removeAttribute("dir");
          delete el.dataset.medilensDir;
        }
        delete records[name];
      }
      continue;
    }
    const out = translateWithSpace(original, lang);
    if (out === null) {
      if (record) delete records[name];
      continue;
    }
    if (out !== current) el.setAttribute(name, out);
    if (name === "placeholder" && lang === "ur" && !el.hasAttribute("dir")) {
      el.setAttribute("dir", "rtl");
      el.dataset.medilensDir = "1";
    } else if (name === "placeholder" && lang !== "ur" && el.dataset.medilensDir) {
      el.removeAttribute("dir");
      delete el.dataset.medilensDir;
    }
    if (!records) {
      records = {};
      attrRecords.set(el, records);
    }
    records[name] = { orig: original, out };
  }
}

function walkElement(el, lang) {
  applyAttributes(el, lang);
  const grouped = applyGroup(el, lang);
  for (const child of Array.from(el.childNodes)) {
    if (child.nodeType === Node.ELEMENT_NODE) walkElement(child, lang);
    else if (child.nodeType === Node.TEXT_NODE && !grouped) applyText(child, lang);
  }
}

function walk(root, lang) {
  if (root.nodeType === Node.TEXT_NODE) {
    const parent = root.parentElement;
    if (parent) walkElement(parent, lang);
    return;
  }
  if (root.nodeType === Node.ELEMENT_NODE && !SKIP_TAGS.has(root.tagName)) walkElement(root, lang);
}

const LanguageContext = createContext({ lang: "en", setLang: () => {}, bindUser: () => {}, t: (text) => text });

export function LanguageProvider({ children }) {
  const [userKey, setUserKey] = useState(null);
  const [lang, setLangState] = useState(() => readStoredLanguage(null));

  const bindUser = useCallback((key) => {
    setUserKey(key);
    setLangState(readStoredLanguage(key));
  }, []);

  const setLang = useCallback(
    (next) => {
      setLangState(next);
      try {
        localStorage.setItem(keyFor(userKey), next);
      } catch (error) {}
    },
    [userKey]
  );

  useEffect(() => {
    document.documentElement.lang = lang === "ur" ? "ur" : lang === "ro" ? "ur-Latn" : "en";
    document.documentElement.classList.toggle("lang-ur", lang === "ur");
  }, [lang]);

  useEffect(() => {
    const root = document.getElementById("root");
    if (!root) return undefined;
    let frame = 0;
    const pending = new Set();
    const observer = new MutationObserver((records) => {
      for (const record of records) {
        if (record.type === "childList") record.addedNodes.forEach((node) => pending.add(node));
        else pending.add(record.target);
      }
      if (!frame) {
        frame = requestAnimationFrame(() => {
          frame = 0;
          observer.disconnect();
          pending.forEach((node) => {
            if (node.isConnected) walk(node, lang);
          });
          pending.clear();
          observe();
        });
      }
    });
    const observe = () =>
      observer.observe(root, {
        subtree: true,
        childList: true,
        characterData: true,
        attributes: true,
        attributeFilter: ATTRIBUTES,
      });
    walk(root, lang);
    observe();
    return () => {
      observer.disconnect();
      if (frame) cancelAnimationFrame(frame);
    };
  }, [lang]);

  const t = useCallback((text) => translate(text, lang) ?? text, [lang]);
  const value = useMemo(() => ({ lang, setLang, bindUser, t }), [lang, setLang, bindUser, t]);
  return <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>;
}

export function useLanguage() {
  return useContext(LanguageContext);
}
