const KEY = "medilens-patient";

let current = 1;

try {
  const saved = Number(window.localStorage.getItem(KEY));
  if (Number.isInteger(saved) && saved > 0) current = saved;
} catch (error) {}

export function getActivePatientId() {
  return current;
}

export function setActivePatientId(id) {
  current = id;
  try {
    window.localStorage.setItem(KEY, String(id));
  } catch (error) {}
}
