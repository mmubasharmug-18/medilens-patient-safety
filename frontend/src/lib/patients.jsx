import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { getActivePatientId, setActivePatientId } from "./activePatient.js";
import { fetchPatients } from "./api.js";
import { useAuth } from "./auth.jsx";

const PatientContext = createContext(null);

export function PatientProvider({ children }) {
  const { user } = useAuth();
  const userId = user ? user.id : null;
  const [patients, setPatients] = useState([]);
  const [activeId, setActiveId] = useState(getActivePatientId());

  const refresh = useCallback(() => {
    return fetchPatients()
      .then((data) => {
        setPatients(data.patients);
        if (data.patients.length > 0 && !data.patients.some((patient) => patient.id === getActivePatientId())) {
          setActivePatientId(data.patients[0].id);
          setActiveId(data.patients[0].id);
        }
        return data.patients;
      })
      .catch(() => []);
  }, []);

  useEffect(() => {
    if (userId === null) {
      setPatients([]);
      return;
    }
    refresh();
  }, [refresh, userId]);

  const select = useCallback((id) => {
    setActivePatientId(id);
    setActiveId(id);
  }, []);

  const value = useMemo(() => ({ patients, activeId, select, refresh }), [patients, activeId, select, refresh]);
  return <PatientContext.Provider value={value}>{children}</PatientContext.Provider>;
}

export function usePatients() {
  return useContext(PatientContext);
}
