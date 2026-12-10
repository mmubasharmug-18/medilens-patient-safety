from app.services.labs import get_labs

ORGANS = [
    {"key": "kidney", "label": "Kidney", "ur": "گردے", "ro": "Gurde", "column": "kidney_load"},
    {"key": "liver", "label": "Liver", "ur": "جگر", "ro": "Jigar", "column": "liver_load"},
    {"key": "stomach", "label": "Stomach", "ur": "معدہ", "ro": "Meda", "column": "stomach_load"},
]

CONDITION_WORDS = {
    "kidney": ("kidney", "renal", "ckd"),
    "liver": ("liver", "hepatic", "hepatitis", "cirrhosis"),
    "stomach": ("ulcer", "gastritis", "gerd", "stomach"),
}

LAB_SIGNALS = {
    "kidney": (("creatinine", "high"), ("egfr", "low"), ("urea", "high")),
    "liver": (("alt", "high"), ("ast", "high"), ("alp", "high"), ("bilirubin", "high"), ("albumin", "low")),
    "stomach": (("hemoglobin", "low"),),
}

DRUG_CAP = 8.0
DRUG_MAX = 60.0
CONDITION_POINTS = 15.0
LAB_POINTS = {"mild": 6.0, "marked": 12.0}
LAB_MAX = 25.0
AGE_POINTS = 5.0
AGE_LIMIT = 65


def level_for(percent):
    if percent < 35:
        return "low"
    if percent < 65:
        return "moderate"
    return "high"


def _advice(organ, level):
    name_en, name_ur, name_ro = organ["label"], organ["ur"], organ["ro"]
    if level == "high":
        return (
            f"{name_en} load is high. Ask the doctor or pharmacist to review the medicines that strain it.",
            f"{name_ur} پر بوجھ زیادہ ہے۔ ڈاکٹر یا فارماسسٹ سے ان دواؤں کا جائزہ لینے کو کہیں۔",
            f"{name_ro} par bojh zyada hai. Doctor ya pharmacist se in dawaon ka jaiza lene ko kahein.",
        )
    if level == "moderate":
        return (
            f"{name_en} load is moderate. Check with a pharmacist before adding new medicines.",
            f"{name_ur} پر بوجھ درمیانہ ہے۔ نئی دوا لینے سے پہلے مشورہ کریں۔",
            f"{name_ro} par bojh darmiyana hai. Nayi dawa lene se pehle mashwara karein.",
        )
    return (
        f"{name_en} load is low.",
        f"{name_ur} پر بوجھ کم ہے۔",
        f"{name_ro} par bojh kam hai.",
    )


def _timed_ids(conn, patient_id):
    rows = conn.execute(
        "SELECT DISTINCT dt.patient_medicine_id AS pm_id FROM dose_times dt "
        "JOIN patient_medicines pm ON pm.id = dt.patient_medicine_id WHERE pm.patient_id = ?",
        (patient_id,),
    ).fetchall()
    return {row["pm_id"] for row in rows}


def compute_organs(conn, patient, medicines, assume_timed=()):
    loads = {
        row["id"]: row
        for row in conn.execute("SELECT id, kidney_load, liver_load, stomach_load FROM salts")
    }
    timed = _timed_ids(conn, patient["id"]) | set(assume_timed)
    labs = {lab["test"]: lab for lab in get_labs(conn, patient["id"])}
    results = []

    for organ in ORGANS:
        contributors = []
        raw = 0.0
        for med in medicines:
            load = loads[med["salt_id"]][organ["column"]]
            if load == 0:
                continue
            weight = 1.0 if med["pm_id"] in timed else 0.5
            points = load * weight / DRUG_CAP * DRUG_MAX
            raw += points
            contributors.append({"type": "medicine", "source": med["brand"], "points": round(points, 1)})
        drug_points = min(DRUG_MAX, raw)

        extra = 0.0
        text = " ".join(patient["conditions"]).lower()
        if any(word in text for word in CONDITION_WORDS[organ["key"]]):
            extra += CONDITION_POINTS
            contributors.append({"type": "condition", "source": "Existing condition", "points": CONDITION_POINTS})

        lab_total = 0.0
        for test, direction in LAB_SIGNALS[organ["key"]]:
            lab = labs.get(test)
            if lab and lab["status"] == direction:
                points = LAB_POINTS[lab["degree"]]
                lab_total += points
                contributors.append({"type": "lab", "source": f"{lab['name']} {direction}", "points": points})
        lab_total = min(LAB_MAX, lab_total)
        extra += lab_total

        if organ["key"] == "kidney" and patient["age"] >= AGE_LIMIT:
            extra += AGE_POINTS
            contributors.append({"type": "age", "source": f"Age {patient['age']}", "points": AGE_POINTS})

        percent = int(round(min(100.0, drug_points + extra)))
        level = level_for(percent)
        advice = _advice(organ, level)
        contributors.sort(key=lambda c: -c["points"])
        results.append(
            {
                "key": organ["key"],
                "label": organ["label"],
                "label_ur": organ["ur"],
                "label_ro": organ["ro"],
                "percent": percent,
                "level": level,
                "contributors": contributors,
                "advice": {"en": advice[0], "ur": advice[1], "ro": advice[2]},
            }
        )
    return results
