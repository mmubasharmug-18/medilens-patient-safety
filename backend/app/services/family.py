from app.services.overview import load_medicines, load_patient
from app.services.safety import collect_alerts

SEXES = ("Male", "Female")
MAX_ITEMS = 15


def _clean_list(values, label):
    cleaned = []
    for value in values:
        text = " ".join(str(value).split())
        if not text:
            continue
        if len(text) > 60:
            raise ValueError(f"Each {label} must be under 60 characters")
        if text.lower() not in [c.lower() for c in cleaned]:
            cleaned.append(text)
    if len(cleaned) > MAX_ITEMS:
        raise ValueError(f"Too many {label} entries")
    return cleaned


def list_patients(conn, user_id=None):
    if user_id is None:
        rows = conn.execute("SELECT id FROM patients ORDER BY id").fetchall()
    else:
        rows = conn.execute("SELECT id FROM patients WHERE user_id = ? ORDER BY id", (user_id,)).fetchall()
    result = []
    for row in rows:
        patient = load_patient(conn, row["id"])
        medicines = load_medicines(conn, row["id"])
        alerts = collect_alerts(conn, patient, medicines)
        patient["medicine_count"] = len(medicines)
        patient["alert_count"] = len(alerts)
        patient["major_alerts"] = sum(1 for a in alerts if a["severity"] == "major")
        result.append(patient)
    return result


def _validate(name, age, sex, conditions, allergies):
    name = " ".join(name.split())
    if not name or len(name) > 60:
        raise ValueError("Name is required and must be under 60 characters")
    if not isinstance(age, int) or age < 0 or age > 120:
        raise ValueError("Age must be between 0 and 120")
    if sex not in SEXES:
        raise ValueError("Sex must be Male or Female")
    return name, _clean_list(conditions, "condition"), _clean_list(allergies, "allergy")


def create_patient(conn, name, age, sex, conditions, allergies, user_id=None):
    name, conditions, allergies = _validate(name, age, sex, conditions, allergies)

    cursor = conn.execute(
        "INSERT INTO patients (user_id, name, age, sex) VALUES (?, ?, ?, ?)", (user_id, name, age, sex)
    )
    patient_id = cursor.lastrowid
    for condition in conditions:
        conn.execute("INSERT INTO patient_conditions (patient_id, condition) VALUES (?, ?)", (patient_id, condition))
    for allergy in allergies:
        conn.execute("INSERT INTO patient_allergies (patient_id, allergy) VALUES (?, ?)", (patient_id, allergy))
    conn.commit()
    return patient_id


def delete_patient(conn, patient_id, user_id=None):
    if load_patient(conn, patient_id) is None:
        raise LookupError("Patient not found")
    if user_id is None:
        count = conn.execute("SELECT COUNT(*) FROM patients").fetchone()[0]
    else:
        count = conn.execute("SELECT COUNT(*) FROM patients WHERE user_id = ?", (user_id,)).fetchone()[0]
    if count <= 1:
        raise ValueError("The last profile cannot be deleted")
    conn.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
    conn.commit()


def update_patient(conn, patient_id, name, age, sex, conditions, allergies):
    if load_patient(conn, patient_id) is None:
        raise LookupError("Patient not found")
    name, conditions, allergies = _validate(name, age, sex, conditions, allergies)
    conn.execute("UPDATE patients SET name = ?, age = ?, sex = ? WHERE id = ?", (name, age, sex, patient_id))
    conn.execute("DELETE FROM patient_conditions WHERE patient_id = ?", (patient_id,))
    conn.execute("DELETE FROM patient_allergies WHERE patient_id = ?", (patient_id,))
    for condition in conditions:
        conn.execute("INSERT INTO patient_conditions (patient_id, condition) VALUES (?, ?)", (patient_id, condition))
    for allergy in allergies:
        conn.execute("INSERT INTO patient_allergies (patient_id, allergy) VALUES (?, ?)", (patient_id, allergy))
    conn.commit()
