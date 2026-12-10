from app.services.interactions import SEVERITY_RANK, count_by_severity
from app.services.organs import compute_organs
from app.services.overview import load_medicines, load_patient
from app.services.safety import collect_alerts
from app.services.score import final_score

VIRTUAL_ID = -1
MAX_ALTERNATIVES = 3


def _candidate(conn, brand_id):
    row = conn.execute(
        "SELECT b.id AS brand_id, b.name AS brand, b.strength, b.form, "
        "s.id AS salt_id, s.slug AS salt_slug, s.name AS salt, s.drug_class "
        "FROM brands b JOIN salts s ON s.id = b.salt_id WHERE b.id = ?",
        (brand_id,),
    ).fetchone()
    if row is None:
        return None
    entry = dict(row)
    entry.update({"pm_id": VIRTUAL_ID, "dose": entry["strength"], "frequency": "Once daily"})
    return entry


def _state(conn, patient, medicines, assume=()):
    alerts = collect_alerts(conn, patient, medicines)
    organs = compute_organs(conn, patient, medicines, assume_timed=assume)
    return alerts, organs, final_score(alerts, organs)


def _verdict(new_alerts):
    worst = max((SEVERITY_RANK[a["severity"]] for a in new_alerts), default=0)
    if worst >= SEVERITY_RANK["major"]:
        return {
            "level": "avoid",
            "title": "Do not buy yet",
            "text": "This medicine has a serious problem with your health profile. Ask your doctor or pharmacist before you buy it.",
        }
    if worst >= SEVERITY_RANK["moderate"]:
        return {
            "level": "ask",
            "title": "Ask your pharmacist first",
            "text": "This medicine may cause a problem. A pharmacist can tell you if it is safe for you.",
        }
    if worst > 0:
        return {
            "level": "ok",
            "title": "Small concerns only",
            "text": "Only minor notes were found. Read them before you buy.",
        }
    return {
        "level": "ok",
        "title": "No problems found",
        "text": "No known problem in the local database. This does not prove it is safe, so still follow your doctor's advice.",
    }


def _confidence(new_alerts):
    if not new_alerts:
        return "Medium"
    return "High" if all(a["confidence"] == "High" for a in new_alerts) else "Medium"


def _alternatives(conn, patient, medicines, candidate):
    rows = conn.execute(
        "SELECT b.id AS brand_id FROM brands b JOIN salts s ON s.id = b.salt_id "
        "WHERE s.drug_class = ? AND s.id != ? GROUP BY s.id ORDER BY s.name",
        (candidate["drug_class"], candidate["salt_id"]),
    ).fetchall()
    found = []
    for row in rows:
        option = _candidate(conn, row["brand_id"])
        if any(m["salt_id"] == option["salt_id"] for m in medicines):
            continue
        alerts = collect_alerts(conn, patient, medicines + [option])
        mine = [a for a in alerts if VIRTUAL_ID in a["pm_ids"]]
        if mine:
            continue
        found.append(
            {
                "brand_id": option["brand_id"],
                "brand": option["brand"],
                "strength": option["strength"],
                "salt": option["salt"],
            }
        )
        if len(found) == MAX_ALTERNATIVES:
            break
    return found


def check_medicine(conn, patient_id, brand_id):
    patient = load_patient(conn, patient_id)
    if patient is None:
        raise LookupError("Patient not found")
    candidate = _candidate(conn, brand_id)
    if candidate is None:
        raise LookupError("Medicine not found in the drug database")

    medicines = load_medicines(conn, patient_id)
    before_alerts, before_organs, before_score = _state(conn, patient, medicines)
    after_alerts, after_organs, after_score = _state(conn, patient, medicines + [candidate], assume=(VIRTUAL_ID,))

    new_alerts = [a for a in after_alerts if VIRTUAL_ID in a["pm_ids"]]
    before_by_key = {o["key"]: o for o in before_organs}
    verdict = _verdict(new_alerts)

    return {
        "candidate": {
            "brand_id": candidate["brand_id"],
            "brand": candidate["brand"],
            "strength": candidate["strength"],
            "form": candidate["form"],
            "salt": candidate["salt"],
            "drug_class": candidate["drug_class"],
        },
        "verdict": verdict,
        "confidence": _confidence(new_alerts),
        "alerts": new_alerts,
        "counts": count_by_severity(new_alerts),
        "score": {
            "before": before_score["value"],
            "after": after_score["value"],
            "change": after_score["value"] - before_score["value"],
        },
        "organs": [
            {
                "key": o["key"],
                "label": o["label"],
                "before": before_by_key[o["key"]]["percent"],
                "after": o["percent"],
                "change": o["percent"] - before_by_key[o["key"]]["percent"],
            }
            for o in after_organs
        ],
        "alternatives": _alternatives(conn, patient, medicines, candidate) if verdict["level"] != "ok" else [],
    }
