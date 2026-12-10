import difflib
import re

CONFIRM_BELOW = 0.85
FUZZY_CUTOFF = 0.82

STOPWORDS = {
    "tablet", "tablets", "capsule", "capsules", "syrup", "injection", "daily", "after", "before", "meals", "meal",
    "patient", "name", "date", "doctor", "signature", "diagnosis", "address", "phone", "age", "male", "female",
    "morning", "evening", "night", "noon", "days", "week", "weeks", "month", "with", "water", "food", "once",
    "twice", "thrice", "times", "every", "hours", "hospital", "clinic", "prescription", "advice", "follow",
    "review", "regular", "daily", "take", "repeat",
}

STRENGTH = re.compile(r"(\d+(?:\.\d+)?)\s*(mg|mcg|g|ml)\b", re.IGNORECASE)
DURATION = re.compile(r"(?:x|for)\s*(\d{1,3})\s*(day|days|d|week|weeks|wk)\b", re.IGNORECASE)
PATTERN = re.compile(r"(?<![\d.])([0-4])\s*[-+/x]\s*([0-4])\s*[-+/x]\s*([0-4])(?![\d.])")

FREQUENCIES = {
    "Once daily": ["08:00"],
    "Twice daily": ["08:00", "20:00"],
    "Three times daily": ["08:00", "14:00", "20:00"],
    "Four times daily": ["08:00", "12:00", "16:00", "20:00"],
    "When needed": [],
}

WORD_FREQUENCY = [
    (re.compile(r"\b(qid|q\.i\.d|four times|4 times)\b", re.IGNORECASE), "Four times daily"),
    (re.compile(r"\b(tds|tid|t\.d\.s|thrice|three times|3 times)\b", re.IGNORECASE), "Three times daily"),
    (re.compile(r"\b(bd|bid|b\.d|twice|two times|2 times)\b", re.IGNORECASE), "Twice daily"),
    (re.compile(r"\b(od|o\.d|once|nocte|hs|at night)\b", re.IGNORECASE), "Once daily"),
    (re.compile(r"\b(prn|sos|when needed|if needed|as needed)\b", re.IGNORECASE), "When needed"),
]


def _normalise(text):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", text.lower())).strip()


def load_vocabulary(conn):
    brands = {}
    for row in conn.execute(
        "SELECT b.id, b.name, b.strength, b.form, s.name AS salt, s.id AS salt_id FROM brands b JOIN salts s ON s.id = b.salt_id"
    ):
        brands.setdefault(_normalise(row["name"]), []).append(dict(row))
    salts = {}
    for row in conn.execute("SELECT id, name FROM salts"):
        salts[_normalise(row["name"])] = dict(row)
    return brands, salts


def _strength_value(text):
    match = STRENGTH.search(text or "")
    if not match:
        return None
    return float(match.group(1)), match.group(2).lower()


def _pick_brand(options, wanted):
    if wanted:
        for option in options:
            if _strength_value(option["strength"]) == wanted:
                return option
    return options[0]


def read_frequency(line):
    pattern = PATTERN.search(line)
    if pattern:
        slots = [int(pattern.group(i)) for i in (1, 2, 3)]
        count = sum(slots)
        if count == 1:
            return "Once daily", FREQUENCIES["Once daily"]
        if count == 2:
            return "Twice daily", FREQUENCIES["Twice daily"]
        if count == 3:
            return "Three times daily", FREQUENCIES["Three times daily"]
        if count >= 4:
            return "Four times daily", FREQUENCIES["Four times daily"]
    for regex, label in WORD_FREQUENCY:
        if regex.search(line):
            return label, FREQUENCIES[label]
    return "Once daily", FREQUENCIES["Once daily"]


def read_duration(line):
    match = DURATION.search(line)
    if not match:
        return None
    number = int(match.group(1))
    unit = match.group(2).lower()
    return number * 7 if unit.startswith(("w", "wk")) else number


def _spans(words):
    for size in (3, 2, 1):
        for start in range(len(words) - size + 1):
            yield start, size, " ".join(words[start:start + size])


def match_line(line, brands, salts):
    words = [w.lower() for w in re.findall(r"[A-Za-z][A-Za-z]+", line)]
    taken = set()
    hits = []

    for start, size, key in _spans(words):
        if any(i in taken for i in range(start, start + size)):
            continue
        if key in brands:
            hits.append(("brand", key, 1.0))
        elif key in salts:
            hits.append(("salt", key, 1.0))
        else:
            continue
        taken.update(range(start, start + size))

    known = list(brands) + list(salts)
    for index, word in enumerate(words):
        if index in taken or len(word) < 5 or word in STOPWORDS:
            continue
        close = difflib.get_close_matches(word, [k for k in known if " " not in k], n=1, cutoff=FUZZY_CUTOFF)
        if not close:
            continue
        ratio = difflib.SequenceMatcher(None, word, close[0]).ratio()
        kind = "brand" if close[0] in brands else "salt"
        hits.append((kind, close[0], ratio))
        taken.add(index)
    return hits


def read_prescription(conn, lines):
    brands, salts = load_vocabulary(conn)
    candidates = {}
    unmatched = []

    for item in lines:
        text, line_confidence = item if isinstance(item, tuple) else (item, 1.0)
        text = text.strip()
        if len(text) < 3:
            continue
        hits = match_line(text, brands, salts)
        if not hits:
            if re.match(r"^\s*(?:\d+[.)]\s*)?(tab|cap|syp|syr|inj)\b\.?", text, re.IGNORECASE):
                unmatched.append(text)
            continue

        wanted = _strength_value(text)
        frequency, times = read_frequency(text)
        duration = read_duration(text)
        dose = f"{wanted[0]:g} {wanted[1]}" if wanted else None

        for kind, key, match_score in hits:
            if kind == "brand":
                option = _pick_brand(brands[key], wanted)
                generic_only = False
            else:
                salt = salts[key]
                options = [b for rows in brands.values() for b in rows if b["salt_id"] == salt["id"]]
                if not options:
                    unmatched.append(text)
                    continue
                option = _pick_brand(sorted(options, key=lambda b: b["name"]), wanted)
                generic_only = True

            score = min(match_score, 0.97) * max(line_confidence, 0.3)
            if generic_only:
                score = min(score, 0.7)
            entry = {
                "brand_id": option["id"],
                "brand": option["name"],
                "strength": option["strength"],
                "form": option["form"],
                "salt": option["salt"],
                "dose": dose or option["strength"],
                "frequency": frequency,
                "times": times,
                "duration_days": duration,
                "confidence": round(score, 2),
                "needs_confirmation": score < CONFIRM_BELOW,
                "matched_by": "generic name" if generic_only else ("spelling" if match_score < 1.0 else "brand name"),
                "line": text,
            }
            current = candidates.get(entry["brand_id"])
            if current is None or entry["confidence"] > current["confidence"]:
                candidates[entry["brand_id"]] = entry

    ordered = sorted(candidates.values(), key=lambda c: -c["confidence"])
    return {"candidates": ordered, "unmatched": unmatched[:10]}
