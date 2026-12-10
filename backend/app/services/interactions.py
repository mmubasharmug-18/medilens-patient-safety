from itertools import combinations

SEVERITY_RANK = {"minor": 1, "moderate": 2, "major": 3}
SEVERITY_PENALTY = {"major": 25, "moderate": 10, "minor": 3}
CONFIDENCE = {"direct": "High", "class": "Medium"}


def _pair_key(id_a, id_b):
    return (id_a, id_b) if id_a < id_b else (id_b, id_a)


def build_pairs(direct_rows, class_rows, groups, slug_to_id):
    candidates = {}

    def offer(id_a, id_b, row, evidence):
        if id_a == id_b:
            return
        key = _pair_key(id_a, id_b)
        entry = {
            "severity": row["severity"],
            "effect": row["effect"],
            "advice": row["advice"],
            "organs": row.get("organs", "") or "",
            "evidence": evidence,
        }
        current = candidates.get(key)
        if current is None:
            candidates[key] = entry
            return
        new_rank = SEVERITY_RANK[entry["severity"]]
        old_rank = SEVERITY_RANK[current["severity"]]
        if new_rank > old_rank or (new_rank == old_rank and evidence == "direct" and current["evidence"] != "direct"):
            candidates[key] = entry

    for row in direct_rows:
        offer(slug_to_id[row["salt_a"]], slug_to_id[row["salt_b"]], row, "direct")

    for row in class_rows:
        members_a = sorted(groups.get(row["group_a"], set()))
        members_b = sorted(groups.get(row["group_b"], set()))
        if row["group_a"] == row["group_b"]:
            for id_a, id_b in combinations(members_a, 2):
                offer(id_a, id_b, row, "class")
        else:
            for id_a in members_a:
                for id_b in members_b:
                    offer(id_a, id_b, row, "class")

    return candidates


def find_alerts(conn, medicines):
    alerts = []
    for first, second in combinations(medicines, 2):
        if first["salt_id"] == second["salt_id"]:
            continue
        low, high = _pair_key(first["salt_id"], second["salt_id"])
        row = conn.execute(
            "SELECT severity, effect, advice, organs, evidence FROM interactions "
            "WHERE salt_a_id = ? AND salt_b_id = ?",
            (low, high),
        ).fetchone()
        if row is None:
            continue
        alerts.append(
            {
                "id": f"{first['pm_id']}-{second['pm_id']}",
                "kind": "interaction",
                "context": "",
                "pm_ids": [first["pm_id"], second["pm_id"]],
                "severity": row["severity"],
                "medicines": [first["brand"], second["brand"]],
                "salts": [first["salt"], second["salt"]],
                "effect": row["effect"],
                "advice": row["advice"],
                "organs": [o for o in row["organs"].split(",") if o],
                "confidence": CONFIDENCE[row["evidence"]],
            }
        )
    alerts.sort(key=lambda a: (-SEVERITY_RANK[a["severity"]], a["medicines"]))
    return alerts


def count_by_severity(alerts):
    counts = {"major": 0, "moderate": 0, "minor": 0}
    for alert in alerts:
        counts[alert["severity"]] += 1
    return counts


def safety_score(counts):
    penalty = sum(SEVERITY_PENALTY[level] * counts[level] for level in counts)
    value = round(100 * 60 / (60 + penalty))
    if value >= 80:
        label = "Good"
    elif value >= 50:
        label = "Needs attention"
    else:
        label = "High risk"

    parts = []
    for level in ("major", "moderate", "minor"):
        if counts[level]:
            parts.append(f"{counts[level]} {level}")
    if parts:
        reason = "Found " + ", ".join(parts) + (" interaction" if sum(counts.values()) == 1 else " interactions") + "."
    else:
        reason = "No known interactions between the current medicines."
    return {"value": value, "label": label, "reason": reason}
