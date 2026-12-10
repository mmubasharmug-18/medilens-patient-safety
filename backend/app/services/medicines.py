import re

from app.services.drugs import same_salt_brands
from app.services.interactions import SEVERITY_RANK
from app.services.overview import load_medicines, load_patient
from app.services.safety import collect_alerts

TIME_PATTERN = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def _times_by_medicine(conn, patient_id):
    rows = conn.execute(
        "SELECT dt.patient_medicine_id AS pm_id, dt.time_of_day AS time "
        "FROM dose_times dt JOIN patient_medicines pm ON pm.id = dt.patient_medicine_id "
        "WHERE pm.patient_id = ? ORDER BY dt.time_of_day",
        (patient_id,),
    ).fetchall()
    times = {}
    for row in rows:
        times.setdefault(row["pm_id"], []).append(row["time"])
    return times


def medicine_view(conn, patient_id):
    patient = load_patient(conn, patient_id)
    if patient is None:
        return None

    medicines = load_medicines(conn, patient_id)
    alerts = collect_alerts(conn, patient, medicines)
    times = _times_by_medicine(conn, patient_id)

    items = []
    for med in medicines:
        related = [a for a in alerts if med["pm_id"] in a["pm_ids"]]
        duplicate = next((a for a in related if a["kind"] == "duplicate"), None)
        top = max(related, key=lambda a: SEVERITY_RANK[a["severity"]], default=None)
        items.append(
            {
                "id": med["pm_id"],
                "brand_id": med["brand_id"],
                "brand": med["brand"],
                "strength": med["strength"],
                "form": med["form"],
                "salt": med["salt"],
                "drug_class": med["drug_class"],
                "dose": med["dose"],
                "frequency": med["frequency"],
                "times": times.get(med["pm_id"], []),
                "also_sold_as": same_salt_brands(conn, med["salt_id"], med["brand"]),
                "duplicate_with": [b for b in duplicate["medicines"] if b != med["brand"]] if duplicate else [],
                "alert_count": len(related),
                "top_severity": top["severity"] if top else None,
            }
        )

    return {"patient": patient, "medicines": items, "alerts": alerts}


def _validate(dose, frequency, times):
    dose = dose.strip()
    frequency = frequency.strip()
    if not dose or len(dose) > 40:
        raise ValueError("Dose is required and must be short")
    if not frequency or len(frequency) > 60:
        raise ValueError("Frequency is required and must be short")
    if len(times) > 8:
        raise ValueError("Too many dose times")
    for value in times:
        if not TIME_PATTERN.match(value):
            raise ValueError(f"Time must look like 08:00, got {value}")
    return dose, frequency


def add_medicine(conn, patient_id, brand_id, dose, frequency, times):
    if load_patient(conn, patient_id) is None:
        raise LookupError("Patient not found")
    if conn.execute("SELECT 1 FROM brands WHERE id = ?", (brand_id,)).fetchone() is None:
        raise LookupError("Medicine not found in the drug database")

    dose, frequency = _validate(dose, frequency, times)

    cursor = conn.execute(
        "INSERT INTO patient_medicines (patient_id, brand_id, dose, frequency) VALUES (?, ?, ?, ?)",
        (patient_id, brand_id, dose, frequency),
    )
    for value in sorted(set(times)):
        conn.execute(
            "INSERT INTO dose_times (patient_medicine_id, time_of_day) VALUES (?, ?)",
            (cursor.lastrowid, value),
        )
    conn.commit()
    return cursor.lastrowid


def remove_medicine(conn, patient_id, pm_id):
    cursor = conn.execute(
        "DELETE FROM patient_medicines WHERE id = ? AND patient_id = ?", (pm_id, patient_id)
    )
    conn.commit()
    return cursor.rowcount > 0


def update_medicine(conn, patient_id, pm_id, dose, frequency, times):
    owner = conn.execute(
        "SELECT 1 FROM patient_medicines WHERE id = ? AND patient_id = ?", (pm_id, patient_id)
    ).fetchone()
    if owner is None:
        raise LookupError("Medicine not found")
    dose, frequency = _validate(dose, frequency, times)
    conn.execute("UPDATE patient_medicines SET dose = ?, frequency = ? WHERE id = ?", (dose, frequency, pm_id))
    conn.execute("DELETE FROM dose_times WHERE patient_medicine_id = ?", (pm_id,))
    for value in sorted(set(times)):
        conn.execute("INSERT INTO dose_times (patient_medicine_id, time_of_day) VALUES (?, ?)", (pm_id, value))
    conn.commit()
