import re
from datetime import date

from app.services.overview import load_patient

TIME_PATTERN = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
REVIEW_SALTS = {"warfarin", "metformin", "insulin", "glimepiride", "gliclazide", "glibenclamide", "digoxin", "lithium"}
DEFAULT_SUHOOR = "05:00"
DEFAULT_IFTAR = "18:00"


def _minutes(text):
    hours, minutes = text.split(":")
    return int(hours) * 60 + int(minutes)


def _clock(total):
    total %= 24 * 60
    return f"{total // 60:02d}:{total % 60:02d}"


def get_settings(conn, patient_id):
    row = conn.execute("SELECT ramadan, suhoor, iftar FROM patient_settings WHERE patient_id = ?", (patient_id,)).fetchone()
    if row is None:
        return {"ramadan": False, "suhoor": DEFAULT_SUHOOR, "iftar": DEFAULT_IFTAR}
    return {"ramadan": bool(row["ramadan"]), "suhoor": row["suhoor"], "iftar": row["iftar"]}


def save_settings(conn, patient_id, ramadan, suhoor, iftar):
    if load_patient(conn, patient_id) is None:
        raise LookupError("Patient not found")
    for value in (suhoor, iftar):
        if not TIME_PATTERN.match(value):
            raise ValueError(f"Time must look like 05:00, got {value}")
    if _minutes(iftar) <= _minutes(suhoor):
        raise ValueError("Iftar must be later in the day than Suhoor")
    conn.execute(
        "INSERT INTO patient_settings (patient_id, ramadan, suhoor, iftar) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(patient_id) DO UPDATE SET ramadan = excluded.ramadan, suhoor = excluded.suhoor, iftar = excluded.iftar",
        (patient_id, 1 if ramadan else 0, suhoor, iftar),
    )
    conn.commit()
    return get_settings(conn, patient_id)


def ramadan_times(count, suhoor, iftar):
    if count <= 0:
        return []
    start = _minutes(iftar)
    if count == 1:
        return [_clock(start)]
    end = _minutes(suhoor) + 24 * 60
    step = (end - start) / (count - 1)
    return [_clock(round(start + step * index)) for index in range(count)]


def _rows(conn, patient_id):
    return conn.execute(
        "SELECT pm.id AS pm_id, b.name AS brand, pm.dose, s.slug AS salt_slug, dt.time_of_day AS time "
        "FROM dose_times dt "
        "JOIN patient_medicines pm ON pm.id = dt.patient_medicine_id "
        "JOIN brands b ON b.id = pm.brand_id "
        "JOIN salts s ON s.id = b.salt_id "
        "WHERE pm.patient_id = ? ORDER BY pm.id, dt.time_of_day",
        (patient_id,),
    ).fetchall()


def schedule(conn, patient_id, day=None):
    if load_patient(conn, patient_id) is None:
        return None
    day = day or date.today().isoformat()
    settings = get_settings(conn, patient_id)
    rows = _rows(conn, patient_id)

    by_med = {}
    for row in rows:
        by_med.setdefault(row["pm_id"], []).append(row)

    taken = {
        (r["patient_medicine_id"], r["time_of_day"])
        for r in conn.execute(
            "SELECT dl.patient_medicine_id, dl.time_of_day FROM dose_log dl "
            "JOIN patient_medicines pm ON pm.id = dl.patient_medicine_id "
            "WHERE pm.patient_id = ? AND dl.taken_on = ?",
            (patient_id, day),
        )
    }

    doses = []
    review = []
    for pm_id, entries in by_med.items():
        originals = [e["time"] for e in entries]
        effective = ramadan_times(len(originals), settings["suhoor"], settings["iftar"]) if settings["ramadan"] else originals
        for original, shown in zip(originals, effective):
            doses.append(
                {
                    "pm_id": pm_id,
                    "brand": entries[0]["brand"],
                    "dose": entries[0]["dose"],
                    "time": shown,
                    "original_time": original,
                    "taken": (pm_id, original) in taken,
                }
            )
        if settings["ramadan"] and entries[0]["salt_slug"] in REVIEW_SALTS:
            review.append(entries[0]["brand"])

    doses.sort(key=lambda d: (d["time"], d["brand"]))
    return {
        "date": day,
        "settings": settings,
        "doses": doses,
        "taken": sum(1 for d in doses if d["taken"]),
        "total": len(doses),
        "ramadan_review": review,
    }


def mark_dose(conn, patient_id, pm_id, original_time, day, taken):
    owner = conn.execute("SELECT 1 FROM patient_medicines WHERE id = ? AND patient_id = ?", (pm_id, patient_id)).fetchone()
    if owner is None:
        raise LookupError("Medicine not found")
    exists = conn.execute(
        "SELECT 1 FROM dose_times WHERE patient_medicine_id = ? AND time_of_day = ?", (pm_id, original_time)
    ).fetchone()
    if exists is None:
        raise LookupError("Dose time not found")
    try:
        date.fromisoformat(day)
    except ValueError:
        raise ValueError("Date must look like 2026-12-01")
    if taken:
        conn.execute(
            "INSERT OR IGNORE INTO dose_log (patient_medicine_id, time_of_day, taken_on) VALUES (?, ?, ?)",
            (pm_id, original_time, day),
        )
    else:
        conn.execute(
            "DELETE FROM dose_log WHERE patient_medicine_id = ? AND time_of_day = ? AND taken_on = ?",
            (pm_id, original_time, day),
        )
    conn.commit()
