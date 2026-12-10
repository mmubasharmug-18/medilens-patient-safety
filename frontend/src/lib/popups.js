const KEY = "medilens-popups";
const EVENT = "medilens-popups-changed";

export function popupsEnabled() {
  try {
    return window.localStorage.getItem(KEY) !== "off";
  } catch (error) {
    return true;
  }
}

export function setPopupsEnabled(enabled) {
  try {
    window.localStorage.setItem(KEY, enabled ? "on" : "off");
  } catch (error) {}
  window.dispatchEvent(new Event(EVENT));
}

export function onPopupsChanged(listener) {
  window.addEventListener(EVENT, listener);
  return () => window.removeEventListener(EVENT, listener);
}
