from app.services.drugs import database_counts
from app.services.interactions import count_by_severity
from app.services.organs import compute_organs
from app.services.safety import collect_alerts
from app.services.score import final_score


def load_patient(conn, patient_id):
    row = conn.execute("SELECT id, name, age, sex FROM patients WHERE id = ?", (patient_id,)).fetchone()
    if row is None:
        return None
    conditions = conn.execute(
        "SELECT condition FROM patient_conditions WHERE patient_id = ? ORDER BY rowid", (patient_id,)
    ).fetchall()
    allergies = conn.execute(
        "SELECT allergy FROM patient_allergies WHERE patient_id = ? ORDER BY rowid", (patient_id,)
    ).fetchall()
    return {
        "id": row["id"],
        "name": row["name"],
        "age": row["age"],
        "sex": row["sex"],
        "conditions": [r["condition"] for r in conditions],
        "allergies": [r["allergy"] for r in allergies],
    }


def load_medicines(conn, patient_id):
    rows = conn.execute(
        "SELECT pm.id AS pm_id, pm.dose, pm.frequency, b.id AS brand_id, b.name AS brand, b.strength, b.form, "
        "s.id AS salt_id, s.slug AS salt_slug, s.name AS salt, s.drug_class "
        "FROM patient_medicines pm "
        "JOIN brands b ON b.id = pm.brand_id "
        "JOIN salts s ON s.id = b.salt_id "
        "WHERE pm.patient_id = ? ORDER BY pm.id",
        (patient_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def load_doses(conn, patient_id):
    rows = conn.execute(
        "SELECT dt.time_of_day AS time, b.name AS brand, pm.dose "
        "FROM dose_times dt "
        "JOIN patient_medicines pm ON pm.id = dt.patient_medicine_id "
        "JOIN brands b ON b.id = pm.brand_id "
        "WHERE pm.patient_id = ? ORDER BY dt.time_of_day, b.name",
        (patient_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def build_overview(conn, patient_id=1):
    patient = load_patient(conn, patient_id)
    if patient is None:
        return None

    medicines = load_medicines(conn, patient_id)
    alerts = collect_alerts(conn, patient, medicines)
    counts = count_by_severity(alerts)
    organs = compute_organs(conn, patient, medicines)
    score = final_score(alerts, organs)

    return {
        "patient": patient,
        "stats": {
            "medicines": len(medicines),
            "distinct_salts": len({m["salt_id"] for m in medicines}),
            "alerts": len(alerts),
            "major_alerts": counts["major"],
            "duplicates": sum(1 for a in alerts if a["kind"] == "duplicate"),
            "safety_score": score["value"],
        },
        "score": score,
        "severity_counts": counts,
        "organs": [{"key": o["key"], "label": o["label"], "percent": o["percent"], "level": o["level"]} for o in organs],
        "alerts": alerts,
        "doses": load_doses(conn, patient_id),
        "database": database_counts(conn),
    }
