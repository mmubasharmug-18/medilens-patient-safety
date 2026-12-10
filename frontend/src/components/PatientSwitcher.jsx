import { UserRound } from "lucide-react";
import { usePatients } from "../lib/patients.jsx";

export default function PatientSwitcher() {
  const { patients, activeId, select } = usePatients();
  if (patients.length === 0) return null;

  return (
    <label className="glass-chip inline-flex items-center gap-2 px-3 py-1.5 text-xs font-semibold text-muted">
      <UserRound size={14} />
      <span className="sr-only">Switch accounts</span>
      <select
        value={activeId}
        onChange={(event) => select(Number(event.target.value))}
        className="cursor-pointer bg-transparent text-sm font-bold text-ink outline-none"
      >
        {patients.map((patient) => (
          <option key={patient.id} value={patient.id}>
            {patient.name}
            {patient.name === "Demo Patient" ? " (sample data)" : ""}
          </option>
        ))}
      </select>
    </label>
  );
}
