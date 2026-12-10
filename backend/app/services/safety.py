from app.services.interactions import SEVERITY_RANK, find_alerts
from app.services.labs import find_lab_alerts

KIND_ORDER = {"duplicate": 0, "interaction": 1, "lab": 2, "profile": 3}
ORGAN_COLUMNS = (("kidney", "kidney_load"), ("liver", "liver_load"), ("stomach", "stomach_load"))


def load_groups(conn):
    groups = {}
    for row in conn.execute("SELECT group_name, salt_id FROM salt_groups"):
        groups.setdefault(row["group_name"], set()).add(row["salt_id"])
    return groups


def find_duplicates(conn, medicines):
    by_salt = {}
    for med in medicines:
        by_salt.setdefault(med["salt_id"], []).append(med)

    alerts = []
    for salt_id, members in by_salt.items():
        if len(members) < 2:
            continue
        salt = conn.execute("SELECT * FROM salts WHERE id = ?", (salt_id,)).fetchone()
        brands = [m["brand"] for m in members]
        organs = [name for name, column in ORGAN_COLUMNS if salt[column] >= 2]
        same_brand = len(set(brands)) == 1
        if same_brand:
            effect = (
                f"{brands[0]} is already in the list, and this adds it again. "
                f"Both contain {salt['name']}, so taking them together gives a double dose by mistake."
            )
            advice = f"Do not take {brands[0]} twice. Keep one entry, or ask the pharmacist."
            brands = [brands[0]]
        else:
            effect = (
                f"{', '.join(brands[:-1])} and {brands[-1]} all contain {salt['name']}. "
                f"Taking them together gives a double dose by mistake."
            )
            advice = "Use only one of them. Ask the pharmacist which one to keep."
        alerts.append(
            {
                "id": f"dup-{salt_id}",
                "kind": "duplicate",
                "context": "",
                "pm_ids": [m["pm_id"] for m in members],
                "severity": "major",
                "medicines": brands,
                "salts": [salt["name"]],
                "effect": effect,
                "advice": advice,
                "organs": organs,
                "confidence": "High",
            }
        )
    return alerts


def _age_matches(trigger, age):
    kind, _, value = trigger.partition(":")
    if not value.isdigit():
        return False
    return age >= int(value) if kind == "min" else age <= int(value)


def _targets(rule, medicines, groups):
    names = rule["target"].split("|")
    if rule["target_kind"] == "salt":
        return [m for m in medicines if m["salt_slug"] in names]
    ids = set()
    for name in names:
        ids |= groups.get(name, set())
    return [m for m in medicines if m["salt_id"] in ids]


def find_profile_alerts(conn, patient, medicines):
    groups = load_groups(conn)
    found = {}

    def add(key, med, severity, effect, advice, organs, confidence, context):
        current = found.get(key)
        if current and SEVERITY_RANK[current["severity"]] >= SEVERITY_RANK[severity]:
            return
        found[key] = {
            "id": f"profile-{med['pm_id']}-{len(found)}",
            "kind": "profile",
            "context": context,
            "pm_ids": [med["pm_id"]],
            "severity": severity,
            "medicines": [med["brand"]],
            "salts": [med["salt"]],
            "effect": effect,
            "advice": advice,
            "organs": [o for o in organs.split(",") if o],
            "confidence": confidence,
        }

    for allergy in patient["allergies"]:
        key = allergy.strip().lower()
        if len(key) < 3:
            continue
        for med in medicines:
            haystack = f"{med['salt']} {med['brand']} {med['drug_class']}".lower()
            if key in haystack:
                add(
                    (med["pm_id"], "allergy", key),
                    med,
                    "major",
                    f"The patient is allergic to {allergy}. {med['brand']} is related to it and can cause a serious allergic reaction.",
                    "Do not take it. Ask the doctor for a different medicine.",
                    "",
                    "High",
                    f"Allergy: {allergy}",
                )

    rules = conn.execute("SELECT * FROM profile_rules ORDER BY id").fetchall()
    for rule in rules:
        keywords = rule["trigger"].split("|")
        contexts = []
        if rule["kind"] == "allergy":
            contexts = [f"Allergy: {a}" for a in patient["allergies"] if any(k in a.lower() for k in keywords)]
        elif rule["kind"] == "condition":
            contexts = [c for c in patient["conditions"] if any(k in c.lower() for k in keywords)]
        elif rule["kind"] == "age" and _age_matches(rule["trigger"], patient["age"]):
            contexts = [f"Age {patient['age']}"]
        if not contexts:
            continue
        for med in _targets(rule, medicines, groups):
            add(
                (med["pm_id"], rule["id"]),
                med,
                rule["severity"],
                rule["effect"],
                rule["advice"],
                rule["organs"],
                rule["confidence"],
                contexts[0],
            )
    return list(found.values())


def collect_alerts(conn, patient, medicines):
    alerts = (
        find_duplicates(conn, medicines)
        + find_alerts(conn, medicines)
        + find_lab_alerts(conn, patient, medicines)
        + find_profile_alerts(conn, patient, medicines)
    )
    alerts.sort(key=lambda a: (-SEVERITY_RANK[a["severity"]], KIND_ORDER[a["kind"]], a["medicines"]))
    return alerts
