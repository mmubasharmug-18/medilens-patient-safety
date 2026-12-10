def copy_sample_patient(conn, user_id):
    template = conn.execute("SELECT id, name, age, sex FROM patients WHERE user_id IS NULL ORDER BY id LIMIT 1").fetchone()
    if template is None:
        return None
    cursor = conn.execute(
        "INSERT INTO patients (user_id, name, age, sex) VALUES (?, ?, ?, ?)",
        (user_id, template["name"], template["age"], template["sex"]),
    )
    new_id = cursor.lastrowid
    source = template["id"]
    conn.execute(
        "INSERT INTO patient_conditions (patient_id, condition) SELECT ?, condition FROM patient_conditions WHERE patient_id = ?",
        (new_id, source),
    )
    conn.execute(
        "INSERT INTO patient_allergies (patient_id, allergy) SELECT ?, allergy FROM patient_allergies WHERE patient_id = ?",
        (new_id, source),
    )
    medicines = conn.execute(
        "SELECT id, brand_id, dose, frequency FROM patient_medicines WHERE patient_id = ? ORDER BY id", (source,)
    ).fetchall()
    for item in medicines:
        created = conn.execute(
            "INSERT INTO patient_medicines (patient_id, brand_id, dose, frequency) VALUES (?, ?, ?, ?)",
            (new_id, item["brand_id"], item["dose"], item["frequency"]),
        )
        conn.execute(
            "INSERT INTO dose_times (patient_medicine_id, time_of_day) SELECT ?, time_of_day FROM dose_times WHERE patient_medicine_id = ?",
            (created.lastrowid, item["id"]),
        )
    conn.execute(
        "INSERT INTO lab_results (patient_id, test_key, value, unit, ref_low, ref_high, taken_on) "
        "SELECT ?, test_key, value, unit, ref_low, ref_high, taken_on FROM lab_results WHERE patient_id = ?",
        (new_id, source),
    )
    conn.commit()
    return new_id


def ensure_profile(conn, user):
    has = conn.execute("SELECT 1 FROM patients WHERE user_id = ? LIMIT 1", (user["id"],)).fetchone()
    if has:
        return
    from app.services import family

    family.create_patient(conn, user["name"], 30, "Male", [], [], user["id"])
