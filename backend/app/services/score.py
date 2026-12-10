from app.services.interactions import count_by_severity, safety_score

KIND_WORDS = {
    "interaction": "interaction",
    "duplicate": "duplicate",
    "profile": "patient profile",
    "lab": "lab result",
}
ORGAN_PENALTY_START = 60
ORGAN_PENALTY_WEIGHT = 0.25
ORGAN_PENALTY_CAP = 0.3


def _first_sentence(text):
    text = " ".join(text.split())
    cut = text.find(". ")
    sentence = text if cut == -1 else text[: cut + 1]
    return sentence if sentence.endswith((".", "!", "?")) else sentence + "."


def _label(value):
    if value >= 80:
        return "Good"
    if value >= 50:
        return "Needs attention"
    return "High risk"


def final_score(alerts, organs):
    counts = count_by_severity(alerts)
    base = safety_score(counts)

    penalty = sum(max(0, organ["percent"] - ORGAN_PENALTY_START) / 100 * ORGAN_PENALTY_WEIGHT for organ in organs)
    penalty = min(ORGAN_PENALTY_CAP, penalty)
    value = round(base["value"] * (1 - penalty))

    ranked = [a for a in alerts if a["severity"] == "major"] or alerts[:2]

    drivers = [
        {
            "severity": alert["severity"],
            "kind": alert["kind"],
            "text": f"{' + '.join(alert['medicines'])} ({KIND_WORDS[alert['kind']]})",
            "short": f"{' + '.join(alert['medicines'])}: {_first_sentence(alert['effect'])}",
        }
        for alert in ranked
    ][:3]

    stressed = [organ["label"].lower() for organ in organs if organ["level"] == "high"]
    parts = []
    if drivers:
        parts.append("Biggest concern: " + drivers[0]["short"])
        majors = sum(1 for alert in alerts if alert["severity"] == "major")
        more = (majors if majors else len(alerts)) - 1
        if more > 0:
            word = "serious warning" if majors else "warning"
            parts.append(f"{more} more {word}{'s' if more > 1 else ''}.")
    else:
        parts.append("No safety problems found for the current medicines.")
    if stressed:
        parts.append(f"{' and '.join(stressed).capitalize()} load is high.")

    return {
        "value": value,
        "label": _label(value),
        "reason": " ".join(parts),
        "drivers": drivers,
        "counts": counts,
    }
