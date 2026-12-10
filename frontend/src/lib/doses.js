function toMinutes(time) {
  const [hours, minutes] = time.split(":").map(Number);
  return hours * 60 + minutes;
}

export function formatTime(time) {
  const [hours, minutes] = time.split(":").map(Number);
  return `${String(hours).padStart(2, "0")}:${String(minutes).padStart(2, "0")}`;
}

export function formatIn(totalMinutes) {
  if (totalMinutes <= 0) return "now";
  if (totalMinutes < 60) return `in ${totalMinutes} min`;
  const hours = Math.floor(totalMinutes / 60);
  const minutes = totalMinutes % 60;
  return minutes ? `in ${hours} h ${minutes} min` : `in ${hours} h`;
}

export function groupDoses(doses) {
  const groups = new Map();
  for (const dose of doses) {
    if (!groups.has(dose.time)) groups.set(dose.time, []);
    groups.get(dose.time).push({ brand: dose.brand, dose: dose.dose });
  }
  return [...groups.entries()]
    .sort((a, b) => toMinutes(a[0]) - toMinutes(b[0]))
    .map(([time, items]) => ({ time, items }));
}

export function nextDoseGroup(doses, now = new Date()) {
  const groups = groupDoses(doses);
  if (groups.length === 0) return null;
  const current = now.getHours() * 60 + now.getMinutes();
  const upcoming = groups.find((group) => toMinutes(group.time) >= current);
  const target = upcoming ?? groups[0];
  let wait = toMinutes(target.time) - current;
  if (wait < 0) wait += 1440;
  return { ...target, inMinutes: wait, tomorrow: !upcoming };
}
