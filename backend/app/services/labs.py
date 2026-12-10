import math
import re
from datetime import date

from app.services.lab_catalog import BY_KEY, GENERIC_TEXT, TESTS, WARFARIN_TARGET

NUMBER = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?"
RANGE = re.compile(rf"({NUMBER})\s*(?:-|–|—|to)\s*({NUMBER})", re.IGNORECASE)
LIMIT = re.compile(rf"(<=|>=|<|>|≤|≥)\s*({NUMBER})")
VALUE = re.compile(rf"(?<![\w.])({NUMBER})(?![\w])")
CONFIRM_BELOW = 0.85


def _alias_patterns():
    patterns = []
    for entry in TESTS:
        for alias in entry["aliases"]:
            regex = re.compile(r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", re.IGNORECASE)
            patterns.append((len(alias), regex, entry))
    patterns.sort(key=lambda item: -item[0])
    return patterns


ALIAS_PATTERNS = _alias_patterns()


def _to_number(text):
    return float(text.replace(",", ""))


NOTE_START = re.compile(r"^\W*(comments?|notes?|remarks?|interpretation|advice|clinical|suggest\w*|please|kindly|result\s+verified|verified|reference|method)\b", re.IGNORECASE)


CUSTOM_PREFIX = "custom:"
CUSTOM_NAME = re.compile(r"[\w][\w .()+,'\-]{1,59}", re.UNICODE)


def custom_key(name):
    cleaned = re.sub(r"\s+", " ", name or "").strip()
    if cleaned.lower().startswith(CUSTOM_PREFIX):
        cleaned = cleaned[len(CUSTOM_PREFIX):].strip()
    if not CUSTOM_NAME.fullmatch(cleaned):
        raise ValueError("Test name must be 2 to 60 letters or numbers")
    return CUSTOM_PREFIX + cleaned


def entry_for(key):
    if key in BY_KEY:
        return BY_KEY[key]
    if key.startswith(CUSTOM_PREFIX):
        name = key[len(CUSTOM_PREFIX):]
        return {
            "key": key, "name": name, "aliases": [], "unit": "", "ranges": {"default": (None, None)}, "organ": "",
            "plausible": (-1e12, 1e12), "name_ur": name, "name_ro": name, "texts": {}, "exclude": (),
        }
    raise KeyError(key)


def find_test(line):
    lowered = line.lower()
    if NOTE_START.match(line) or re.search(r"\b(comments?|notes?|remarks?)\s*:", lowered):
        return None, None
    if len(re.findall(r"[A-Za-z]{3,}", line)) >= 8:
        return None, None
    if re.search(r"\bratio\b", lowered) and "inr" not in lowered and "international" not in lowered:
        return None, None
    for _, regex, entry in ALIAS_PATTERNS:
        match = regex.search(line)
        if not match:
            continue
        if any(word in lowered for word in entry["exclude"]):
            continue
        return entry, match
    return None, None


def normalise_value(key, value):
    if key == "platelets" and value > 2000:
        return value / 1000
    if key == "wbc" and value > 100:
        return value / 1000
    return value


def parse_line(line, confidence=1.0):
    entry, match = find_test(line)
    if entry is None:
        return None
    rest = line[match.end():]

    ref_low = ref_high = None
    span = None
    range_match = RANGE.search(rest)
    if range_match:
        low, high = _to_number(range_match.group(1)), _to_number(range_match.group(2))
        if low < high:
            ref_low, ref_high, span = low, high, range_match.span()

    numbers = [m for m in VALUE.finditer(rest) if span is None or not (span[0] <= m.start() < span[1])]
    if not numbers:
        return None
    first = numbers[0]
    raw_value = _to_number(first.group(1))

    if span is None:
        limit = LIMIT.search(rest, first.end())
        if limit:
            bound = _to_number(limit.group(2))
            if limit.group(1) in ("<", "<=", "≤"):
                ref_high = bound
            else:
                ref_low = bound

    value = normalise_value(entry["key"], raw_value)
    if ref_low is not None:
        ref_low = normalise_value(entry["key"], ref_low)
    if ref_high is not None:
        ref_high = normalise_value(entry["key"], ref_high)
    low_limit, high_limit = entry["plausible"]
    plausible = low_limit <= value <= high_limit
    score = confidence if plausible else min(confidence, 0.4)
    if not plausible and "." not in first.group(1) and "," not in first.group(1) and raw_value >= 10:
        if span is not None and ref_high is not None:
            top, bottom = ref_high, ref_low
        else:
            bottom, top = entry["ranges"]["default"]
        if top is not None:
            shifted = raw_value / 10
            low_bound = (bottom if bottom is not None else 0) * 0.5
            if low_bound <= shifted <= top * 4 and low_limit <= shifted <= high_limit:
                value = shifted
                score = min(score, 0.5)

    check_high = ref_high if ref_high is not None else entry["ranges"]["default"][1]
    if check_high and value > 5 * check_high:
        score = min(score, 0.8)

    return {
        "test": entry["key"],
        "name": entry["name"],
        "value": value,
        "unit": entry["unit"],
        "ref_low": ref_low,
        "ref_high": ref_high,
        "confidence": round(score, 2),
        "needs_confirmation": score < CONFIRM_BELOW,
        "line": line.strip(),
    }


def parse_lines(lines):
    found = {}
    disputed = set()
    for item in lines:
        text, confidence = item if isinstance(item, tuple) else (item, 1.0)
        text = re.sub(r"\s+", " ", text).strip()
        if len(text) < 3:
            continue
        row = parse_line(text, confidence)
        if row is None:
            continue
        current = found.get(row["test"])
        if current is None or row["confidence"] > current["confidence"]:
            if current is not None and abs(current["value"] - row["value"]) > 0.01 * max(abs(row["value"]), 1e-9):
                disputed.add(row["test"])
            found[row["test"]] = row
        elif abs(current["value"] - row["value"]) > 0.01 * max(abs(current["value"]), 1e-9):
            disputed.add(row["test"])
    for key in disputed:
        found[key]["confidence"] = min(found[key]["confidence"], 0.6)
        found[key]["needs_confirmation"] = True
    return list(found.values())


def parse_text(text):
    return parse_lines(text.splitlines())


def reference_range(entry, sex, ref_low=None, ref_high=None, on_warfarin=False):
    if ref_low is not None or ref_high is not None:
        return ref_low, ref_high, "report"
    if entry["key"] == "inr" and on_warfarin:
        return WARFARIN_TARGET[0], WARFARIN_TARGET[1], "warfarin target"
    ranges = entry["ranges"]
    low, high = ranges.get((sex or "").lower(), ranges["default"])
    return low, high, "standard"


def _gauge(value, low, high):
    if low is not None and high is not None:
        span = high - low
        axis_min = max(0.0, low - span * 0.75)
        axis_max = high + span * 0.75
    elif high is not None:
        axis_min, axis_max = 0.0, high * 1.6
    else:
        axis_min, axis_max = 0.0, low * 2.0
    width = axis_max - axis_min or 1.0

    def fraction(number):
        return max(0.0, min(1.0, (number - axis_min) / width))

    return {
        "zone_start": round(fraction(low) if low is not None else 0.0, 4),
        "zone_end": round(fraction(high) if high is not None else 1.0, 4),
        "marker": round(fraction(value), 4),
    }


def classify(key, value, sex=None, ref_low=None, ref_high=None, on_warfarin=False):
    entry = entry_for(key)
    low, high, source = reference_range(entry, sex, ref_low, ref_high, on_warfarin)

    status = "normal"
    deviation = 0.0
    if low is not None and value < low:
        status = "low"
        deviation = (low - value) / low if low else 0.0
    elif high is not None and value > high:
        status = "high"
        deviation = (value - high) / high if high else 0.0

    degree = "normal" if status == "normal" else ("marked" if deviation >= 0.25 else "mild")
    texts = entry["texts"].get(status) or GENERIC_TEXT[status]

    return {
        "status": status,
        "degree": degree,
        "ref_low": low,
        "ref_high": high,
        "range_source": source,
        "gauge": _gauge(value, low, high),
        "explanation": {"en": texts[0], "ur": texts[1], "ro": texts[2]},
    }


def catalog():
    return [
        {"key": e["key"], "name": e["name"], "unit": e["unit"], "name_ur": e["name_ur"], "name_ro": e["name_ro"]}
        for e in TESTS
    ]


def _patient_sex(conn, patient_id):
    row = conn.execute("SELECT sex FROM patients WHERE id = ?", (patient_id,)).fetchone()
    return row["sex"] if row else None


def _on_warfarin(conn, patient_id):
    row = conn.execute(
        "SELECT 1 FROM patient_medicines pm JOIN brands b ON b.id = pm.brand_id JOIN salts s ON s.id = b.salt_id "
        "WHERE pm.patient_id = ? AND s.slug = 'warfarin'",
        (patient_id,),
    ).fetchone()
    return row is not None


def get_labs(conn, patient_id):
    sex = _patient_sex(conn, patient_id)
    warfarin = _on_warfarin(conn, patient_id)
    rows = conn.execute(
        "SELECT test_key, value, unit, ref_low, ref_high, taken_on FROM lab_results WHERE patient_id = ?",
        (patient_id,),
    ).fetchall()
    order = {entry["key"]: index for index, entry in enumerate(TESTS)}
    results = []
    for row in sorted(rows, key=lambda r: order.get(r["test_key"], 999)):
        entry = entry_for(row["test_key"])
        info = classify(row["test_key"], row["value"], sex, row["ref_low"], row["ref_high"], warfarin)
        results.append(
            {
                "test": row["test_key"],
                "name": entry["name"],
                "name_ur": entry["name_ur"],
                "name_ro": entry["name_ro"],
                "value": row["value"],
                "unit": row["unit"],
                "taken_on": row["taken_on"],
                **info,
            }
        )
    return results


def lab_summary(results):
    flagged = [r for r in results if r["status"] != "normal"]
    total, count = len(results), len(flagged)
    if total == 0:
        return {"total": 0, "flagged": 0, "en": "No lab results saved yet.", "ur": "", "ro": ""}
    names = ", ".join(r["name"] for r in flagged[:4])
    return {
        "total": total,
        "flagged": count,
        "en": f"{count} of {total} results are outside the normal range." + (f" ({names})" if count else ""),
        "ur": f"{total} میں سے {count} نتائج نارمل حد سے باہر ہیں۔ براہِ کرم رپورٹ ڈاکٹر کو دکھائیں۔"
        if count
        else f"تمام {total} نتائج نارمل ہیں۔",
        "ro": f"{total} mein se {count} nateeje normal had se bahar hain. Barah-e-meharbani report doctor ko dikhayein."
        if count
        else f"Tamam {total} nateeje normal hain.",
    }


def save_labs(conn, patient_id, rows, taken_on=None):
    if conn.execute("SELECT 1 FROM patients WHERE id = ?", (patient_id,)).fetchone() is None:
        raise LookupError("Patient not found")
    stamp = taken_on or date.today().isoformat()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", stamp):
        raise ValueError("Date must look like 2026-11-20")
    if not rows:
        raise ValueError("No results to save")

    cleaned = []
    for row in rows:
        key = row["test"]
        low_ref, high_ref = row.get("ref_low"), row.get("ref_high")
        value = row["value"]
        if not math.isfinite(value):
            raise ValueError("Value must be a number")
        if key in BY_KEY:
            low_limit, high_limit = BY_KEY[key]["plausible"]
            if not (low_limit <= value <= high_limit):
                raise ValueError(f"{BY_KEY[key]['name']} value {value} is outside the believable range. Please check it.")
            unit = row.get("unit") or BY_KEY[key]["unit"]
        else:
            key = custom_key(key)
            if low_ref is None and high_ref is None:
                raise ValueError(f"Add the reference range (min and max) for {key[len(CUSTOM_PREFIX):]}")
            if low_ref is not None and high_ref is not None and low_ref >= high_ref:
                raise ValueError("Reference min must be smaller than max")
            unit = (row.get("unit") or "").strip()[:20]
        cleaned.append((patient_id, key, float(value), unit, low_ref, high_ref, stamp))

    conn.executemany(
        "INSERT OR REPLACE INTO lab_results (patient_id, test_key, value, unit, ref_low, ref_high, taken_on) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        cleaned,
    )
    conn.commit()
    return len(cleaned)


def delete_lab(conn, patient_id, key):
    cursor = conn.execute("DELETE FROM lab_results WHERE patient_id = ? AND test_key = ?", (patient_id, key))
    conn.commit()
    return cursor.rowcount > 0


def _group_ids(conn):
    groups = {}
    for row in conn.execute("SELECT group_name, salt_id FROM salt_groups"):
        groups.setdefault(row["group_name"], set()).add(row["salt_id"])
    return groups


def find_lab_alerts(conn, patient, medicines):
    labs = get_labs(conn, patient["id"])
    flagged = {r["test"]: r for r in labs if r["status"] != "normal"}
    if not flagged or not medicines:
        return []

    groups = _group_ids(conn)
    found = {}
    for rule in conn.execute("SELECT * FROM lab_rules ORDER BY id"):
        lab = flagged.get(rule["test_key"])
        if lab is None or lab["status"] != rule["direction"]:
            continue
        names = rule["target"].split("|")
        if rule["target_kind"] == "salt":
            targets = [m for m in medicines if m["salt_slug"] in names]
        else:
            ids = set()
            for name in names:
                ids |= groups.get(name, set())
            targets = [m for m in medicines if m["salt_id"] in ids]

        context = " ".join(filter(None, [lab["name"], f"{lab['value']:g}", lab["unit"], f"({lab['status']})"]))
        for med in targets:
            key = (med["pm_id"], rule["effect"])
            if key in found:
                if context not in found[key]["context"]:
                    found[key]["context"] += f"; {context}"
                continue
            found[key] = {
                "id": f"lab-{med['pm_id']}-{rule['id']}",
                "kind": "lab",
                "context": context,
                "pm_ids": [med["pm_id"]],
                "severity": rule["severity"],
                "medicines": [med["brand"]],
                "salts": [med["salt"]],
                "effect": rule["effect"],
                "advice": rule["advice"],
                "organs": [o for o in rule["organs"].split(",") if o],
                "confidence": rule["confidence"],
            }
    return list(found.values())

