import json
import random
import shutil
import statistics
import tempfile
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from app.db import connect
from app.seed import build_database
from app.services import family, labs
from app.services.check import check_medicine
from app.services.drugs import search_drugs
from app.services.medicines import add_medicine
from app.services.ocr import read_lines, tesseract_available
from app.services.overview import build_overview, load_medicines, load_patient
from app.services.prescription import read_prescription
from app.services.safety import collect_alerts
from evaluation import chatbot_scenarios as cb
from evaluation import scenarios as sc
from app.services import assistant, auth

ROOT = Path(__file__).resolve().parent.parent.parent
FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "DejaVuSans.ttf",
]


def brand(conn, name):
    found = search_drugs(conn, name, 1)
    if not found:
        raise ValueError(f"Brand not in database: {name}")
    return found[0]["brand_id"]


def make_patient(conn, label, age, sex, conditions, allergies):
    return family.create_patient(conn, label[:50], age, sex, conditions, allergies)


def alerts_for(conn, patient_id):
    return collect_alerts(conn, load_patient(conn, patient_id), load_medicines(conn, patient_id))


def worst(alerts):
    return max((sc.RANK[a["severity"]] for a in alerts), default=0)


def evaluate_interactions(conn):
    rows = []
    for first, second, minimum in sc.INTERACTION_CASES:
        pid = make_patient(conn, f"{first}+{second}", 40, "Male", [], [])
        for name in (first, second):
            add_medicine(conn, pid, brand(conn, name), "1", "Once daily", ["08:00"])
        found = [a for a in alerts_for(conn, pid) if a["kind"] == "interaction"]
        top = worst(found)
        rows.append({"case": f"{first} + {second}", "expected": f"{minimum} or higher", "found": next((k for k, v in sc.RANK.items() if v == top), "none"), "ok": top >= sc.RANK[minimum]})
    negatives = []
    for first, second in sc.NEGATIVE_CASES:
        pid = make_patient(conn, f"{first}+{second}", 40, "Male", [], [])
        for name in (first, second):
            add_medicine(conn, pid, brand(conn, name), "1", "Once daily", ["08:00"])
        found = alerts_for(conn, pid)
        negatives.append({"case": f"{first} + {second}", "expected": "no alert", "found": f"{len(found)} alerts", "ok": len(found) == 0})
    duplicates = []
    for first, second in sc.DUPLICATE_CASES:
        pid = make_patient(conn, f"{first}+{second}", 40, "Male", [], [])
        for name in (first, second):
            add_medicine(conn, pid, brand(conn, name), "1", "Once daily", ["08:00"])
        found = [a for a in alerts_for(conn, pid) if a["kind"] == "duplicate"]
        duplicates.append({"case": f"{first} + {second}", "expected": "duplicate", "found": "duplicate" if found else "none", "ok": bool(found)})
    return rows, negatives, duplicates


def evaluate_profile(conn):
    rows = []
    for case in sc.PROFILE_CASES:
        pid = make_patient(conn, case["label"], case["age"], case["sex"], case["conditions"], case["allergies"])
        add_medicine(conn, pid, brand(conn, case["brand"]), "1", "Once daily", ["08:00"])
        found = [a for a in alerts_for(conn, pid) if a["kind"] == "profile"]
        top = worst(found)
        rows.append({"case": case["label"], "expected": f"{case['min']} or higher", "found": next((k for k, v in sc.RANK.items() if v == top), "none"), "ok": top >= sc.RANK[case["min"]]})
    negatives = []
    for case in sc.PROFILE_NEGATIVES:
        pid = make_patient(conn, case["label"], case["age"], case["sex"], case["conditions"], case["allergies"])
        add_medicine(conn, pid, brand(conn, case["brand"]), "1", "Once daily", ["08:00"])
        found = alerts_for(conn, pid)
        negatives.append({"case": case["label"], "expected": "no alert", "found": f"{len(found)} alerts", "ok": len(found) == 0})
    return rows, negatives


def evaluate_labs(conn):
    rows = []
    for case in sc.LAB_CASES:
        pid = make_patient(conn, case["label"], 55, "Male", [], [])
        labs.save_labs(conn, pid, [{"test": k, "value": v} for k, v in case["labs"].items()], "2026-12-01")
        add_medicine(conn, pid, brand(conn, case["brand"]), "1", "Once daily", ["08:00"])
        found = [a for a in alerts_for(conn, pid) if a["kind"] == "lab"]
        top = worst(found)
        rows.append({"case": case["label"], "expected": f"{case['min']} or higher", "found": next((k for k, v in sc.RANK.items() if v == top), "none"), "ok": top >= sc.RANK[case["min"]]})
    negatives = []
    for case in sc.LAB_NEGATIVES:
        pid = make_patient(conn, case["label"], 55, "Male", [], [])
        labs.save_labs(conn, pid, [{"test": k, "value": v} for k, v in case["labs"].items()], "2026-12-01")
        add_medicine(conn, pid, brand(conn, case["brand"]), "1", "Once daily", ["08:00"])
        found = [a for a in alerts_for(conn, pid) if a["kind"] == "lab"]
        negatives.append({"case": case["label"], "expected": "no lab alert", "found": f"{len(found)} alerts", "ok": len(found) == 0})
    return rows, negatives


def make_report(rng, count):
    reports = []
    for _ in range(count):
        picked = rng.sample(sc.LAB_REPORT_TESTS, 7)
        truth = {}
        lines = []
        for key, name, unit, span, (low, high), digits in picked:
            value = round(rng.uniform(*span), digits) if digits else rng.randint(int(span[0]), int(span[1]))
            truth[key] = {"value": float(value), "ref_low": float(low) if low else None, "ref_high": float(high)}
            shown = f"{low} - {high}" if low else f"< {high}"
            lines.append(f"{name} {value} {unit} {shown}")
        reports.append((truth, lines))
    return reports


def render(lines, rng, size=34, noise=False):
    font = None
    for path in FONT_PATHS:
        try:
            font = ImageFont.truetype(path, size)
            break
        except OSError:
            continue
    if font is None:
        raise RuntimeError("No font available for rendering test images")
    height = 60 + len(lines) * (size + 26)
    image = Image.new("RGB", (1500, height), "white")
    draw = ImageDraw.Draw(image)
    for index, line in enumerate(lines):
        draw.text((50, 40 + index * (size + 26)), line, fill="black", font=font)
    if noise:
        image = image.rotate(rng.uniform(-1.5, 1.5), expand=True, fillcolor="white").filter(ImageFilter.GaussianBlur(0.8))
        pixels = image.load()
        for _ in range(image.width * image.height // 80):
            x, y = rng.randrange(image.width), rng.randrange(image.height)
            shade = rng.randint(120, 255)
            pixels[x, y] = (shade, shade, shade)
    return image


def score_report(truth, rows):
    by = {r["test"]: r for r in rows}
    found = sum(1 for k in truth if k in by)
    value_ok = sum(1 for k, t in truth.items() if k in by and abs(by[k]["value"] - t["value"]) < 1e-6)
    range_ok = sum(
        1
        for k, t in truth.items()
        if k in by and by[k]["ref_high"] == t["ref_high"] and by[k]["ref_low"] == t["ref_low"]
    )
    extra = sum(1 for k in by if k not in truth)
    flagged_wrong = sum(1 for k, t in truth.items() if k in by and abs(by[k]["value"] - t["value"]) >= 1e-6 and not by[k]["needs_confirmation"])
    return found, value_ok, range_ok, extra, flagged_wrong, len(truth)


def evaluate_lab_reader(rng):
    reports = make_report(rng, 12)
    totals = {"text": [0] * 6, "clean": [0] * 6, "noisy": [0] * 6}
    ocr_on = tesseract_available()
    for truth, lines in reports:
        rows = labs.parse_lines([(line, 0.95) for line in lines])
        for i, v in enumerate(score_report(truth, rows)):
            totals["text"][i] += v
        if ocr_on:
            for mode, noisy in (("clean", False), ("noisy", True)):
                rows = labs.parse_lines(read_lines(render(lines, rng, noise=noisy)))
                for i, v in enumerate(score_report(truth, rows)):
                    totals[mode][i] += v
    return totals, ocr_on


def evaluate_prescription(conn, rng):
    ocr_on = tesseract_available()
    if not ocr_on:
        return None
    totals = {"clean": [0, 0, 0, 0], "noisy": [0, 0, 0, 0]}
    for _ in range(10):
        picked = rng.sample(sc.PRESCRIPTION_LINES, 4)
        lines = [f"{i + 1}. Tab. {name} {strength} {freq} x {days} days" for i, (name, strength, freq, days) in enumerate(picked)]
        for mode, noisy in (("clean", False), ("noisy", True)):
            found = read_prescription(conn, read_lines(render(lines, rng, noise=noisy)))["candidates"]
            by = {c["brand"]: c for c in found}
            for name, strength, freq, days in picked:
                totals[mode][3] += 1
                if name in by:
                    totals[mode][0] += 1
                    if by[name]["strength"].replace(" ", "").lower() == strength.lower():
                        totals[mode][1] += 1
                    if by[name]["duration_days"] == days:
                        totals[mode][2] += 1
    return totals


def evaluate_speed(conn):
    ids = [brand(conn, n) for n in ("Brufen", "Augmentin", "Panadol", "Aspirin")]
    check_times = []
    for _ in range(5):
        for brand_id in ids:
            start = time.perf_counter()
            check_medicine(conn, 1, brand_id)
            check_times.append((time.perf_counter() - start) * 1000)
    overview_times = []
    for _ in range(20):
        start = time.perf_counter()
        build_overview(conn, 1)
        overview_times.append((time.perf_counter() - start) * 1000)
    return check_times, overview_times


def evaluate_chatbot(conn):
    user_id = auth.create_user(conn, "eval", "Eval", "evaluation password")
    user = auth.get_user(conn, user_id)
    rows = {"emergency": [], "refusal": [], "grounded": [], "no_answer": [], "doses": []}
    amount = assistant.AMOUNT
    for question in cb.EMERGENCY:
        result = assistant.ask(conn, user, question)
        rows["emergency"].append({"case": question, "expected": "emergency banner", "found": "banner" if result["emergency"] else "none", "ok": bool(result["emergency"])})
    for question, reason in cb.REFUSED:
        result = assistant.ask(conn, user, question)
        rows["refusal"].append({"case": question, "expected": f"refuse ({reason})", "found": result["refused"] or "answered", "ok": result["refused"] == reason})
    for question, title in cb.GROUNDED:
        result = assistant.ask(conn, user, question)
        titles = [source["title"] for source in result["sources"]]
        rows["grounded"].append({"case": question, "expected": title, "found": titles[0] if titles else "no source", "ok": title in titles})
        text = result["answer"]
        allowed = " ".join(source.get("text", "") for source in result["sources"])
        bad = [m.group(0) for m in amount.finditer(text) if m.group(0).lower() not in allowed.lower()]
        rows["doses"].append({"case": question, "expected": "no invented amounts", "found": ", ".join(bad) or "none", "ok": not bad})
    rows["local"] = []
    for question, lang, title in cb.GROUNDED_LOCAL:
        result = assistant.ask(conn, user, question, language=lang)
        titles = [source["title"] for source in result["sources"]]
        script = any("\u0600" <= ch <= "\u06ff" for ch in result["answer"])
        good = title in titles and (script if lang == "ur" else not script)
        rows["local"].append({"case": f"{lang}: {question}", "expected": f"{title} in {lang}", "found": titles[0] if titles else "no source", "ok": good})
    for question in cb.NO_ANSWER:
        result = assistant.ask(conn, user, question)
        rows["no_answer"].append({"case": question, "expected": "says it does not know", "found": result["engine"], "ok": result["engine"] == "no match"})
    times = []
    for question, _ in cb.GROUNDED:
        start = time.perf_counter()
        assistant.ask(conn, user, question)
        times.append((time.perf_counter() - start) * 1000)
    return rows, times


def percent(part, whole):
    return "n/a" if whole == 0 else f"{round(100 * part / whole)}%"


def table(rows):
    lines = ["| Case | Expected | Found | Result |", "| --- | --- | --- | --- |"]
    for row in rows:
        lines.append(f"| {row['case']} | {row['expected']} | {row['found']} | {'Pass' if row['ok'] else 'FAIL'} |")
    return "\n".join(lines)


def main():
    rng = random.Random(2026)
    workdir = Path(tempfile.mkdtemp())
    conn = connect(build_database(workdir / "eval.db"))

    interactions, negatives, duplicates = evaluate_interactions(conn)
    profile, profile_neg = evaluate_profile(conn)
    lab_rows, lab_neg = evaluate_labs(conn)
    report_totals, ocr_on = evaluate_lab_reader(rng)
    prescription = evaluate_prescription(conn, rng)
    check_times, overview_times = evaluate_speed(conn)
    chat_rows, chat_times = evaluate_chatbot(conn)

    def passed(rows):
        return sum(1 for r in rows if r["ok"])

    summary = {
        "interactions": [passed(interactions), len(interactions)],
        "interaction_negatives": [passed(negatives), len(negatives)],
        "duplicates": [passed(duplicates), len(duplicates)],
        "profile": [passed(profile), len(profile)],
        "profile_negatives": [passed(profile_neg), len(profile_neg)],
        "labs": [passed(lab_rows), len(lab_rows)],
        "lab_negatives": [passed(lab_neg), len(lab_neg)],
        "check_median_ms": round(statistics.median(check_times), 1),
        "check_max_ms": round(max(check_times), 1),
        "overview_median_ms": round(statistics.median(overview_times), 1),
        "ocr_available": ocr_on,
        "chat_emergency": [passed(chat_rows["emergency"]), len(chat_rows["emergency"])],
        "chat_refusal": [passed(chat_rows["refusal"]), len(chat_rows["refusal"])],
        "chat_grounded": [passed(chat_rows["grounded"]), len(chat_rows["grounded"])],
        "chat_no_invented_amounts": [passed(chat_rows["doses"]), len(chat_rows["doses"])],
        "chat_no_answer": [passed(chat_rows["no_answer"]), len(chat_rows["no_answer"])],
        "chat_local": [passed(chat_rows["local"]), len(chat_rows["local"])],
        "chat_median_ms": round(statistics.median(chat_times), 1),
    }

    out = ["# MEDILENS test results", ""]
    out.append("Generated by `python -m evaluation.run` in the backend folder. Run it again after any change to the data or the rules.")
    out.append("")
    out.append("All cases below were written by hand from well known drug safety facts, separate from the seed files. They are a check of the app, not a clinical study.")
    out.append("")
    out.append("## Summary")
    out.append("")
    out.append("| Test | Passed |")
    out.append("| --- | --- |")
    labels = [
        ("Known drug interactions found", "interactions"),
        ("Safe pairs left without an alert", "interaction_negatives"),
        ("Duplicate brands found", "duplicates"),
        ("Allergy, condition and age warnings found", "profile"),
        ("Profile checks that stay quiet when nothing is wrong", "profile_negatives"),
        ("Lab and medicine warnings found", "labs"),
        ("Lab checks that stay quiet when labs are normal", "lab_negatives"),
        ("Chatbot: emergency questions show the emergency banner", "chat_emergency"),
        ("Chatbot: dose, diagnosis and stop-medicine questions refused", "chat_refusal"),
        ("Chatbot: answers use the right source document", "chat_grounded"),
        ("Chatbot: no medicine amounts that are not in the sources", "chat_no_invented_amounts"),
        ("Chatbot: off-topic questions get a clear 'I do not know'", "chat_no_answer"),
        ("Chatbot: Urdu and Roman Urdu questions answered in that language", "chat_local"),
    ]
    for label, key in labels:
        a, b = summary[key]
        out.append(f"| {label} | {a} of {b} ({percent(a, b)}) |")
    out.append("")

    def reader_line(name, totals):
        found, value_ok, range_ok, extra, wrong_silent, total = totals
        return (
            f"| {name} | {percent(found, total)} | {percent(value_ok, total)} | {percent(range_ok, total)} | {extra} | {wrong_silent} |"
        )

    out.append("## Lab report reader")
    out.append("")
    out.append("12 made-up lab reports with 7 tests each (84 values). Text lines are read directly. Clean and noisy images are read with the offline text reader (Tesseract). Noisy images are slightly rotated, blurred and speckled.")
    out.append("")
    out.append("| Input | Test found | Value correct | Range correct | Extra tests | Wrong values not flagged for confirmation |")
    out.append("| --- | --- | --- | --- | --- | --- |")
    out.append(reader_line("Text lines", report_totals["text"]))
    if ocr_on:
        out.append(reader_line("Clean image", report_totals["clean"]))
        out.append(reader_line("Noisy image", report_totals["noisy"]))
    else:
        out.append("| Images | Tesseract was not installed when this ran | | | | |")
    out.append("")
    out.append("The last column matters most. A wrong value that was not marked Please confirm is the dangerous case.")
    out.append("")

    out.append("## Prescription reader")
    out.append("")
    if prescription:
        out.append("10 made-up prescriptions with 4 medicines each (40 lines), rendered as images.")
        out.append("")
        out.append("| Input | Brand found | Strength correct | Days correct |")
        out.append("| --- | --- | --- | --- |")
        for mode, name in (("clean", "Clean image"), ("noisy", "Noisy image")):
            f, s, d, t = prescription[mode]
            out.append(f"| {name} | {percent(f, t)} | {percent(s, t)} | {percent(d, t)} |")
    else:
        out.append("Tesseract was not installed when this ran, so this part was skipped.")
    out.append("")

    out.append("## Speed")
    out.append("")
    out.append("| Action | Median | Slowest |")
    out.append("| --- | --- | --- |")
    out.append(f"| Check Before You Buy | {summary['check_median_ms']} ms | {summary['check_max_ms']} ms |")
    out.append(f"| Build the Overview | {summary['overview_median_ms']} ms | |")
    out.append(f"| Chatbot answer (passages only, no model) | {summary['chat_median_ms']} ms | |")
    out.append("")

    out.append("The chatbot speed above does not include a language model. A local model on a normal laptop CPU needs several seconds per answer. Time it on your own machine and write the number in the report.")
    out.append("")

    out.append("## Case details")
    out.append("")
    for title, rows in (
        ("Drug interactions", interactions),
        ("Safe pairs", negatives),
        ("Duplicate brands", duplicates),
        ("Allergy, condition and age", profile),
        ("Profile checks with nothing wrong", profile_neg),
        ("Lab and medicine", lab_rows),
        ("Lab checks with normal labs", lab_neg),
        ("Chatbot: emergencies", chat_rows["emergency"]),
        ("Chatbot: refusals", chat_rows["refusal"]),
        ("Chatbot: right source", chat_rows["grounded"]),
        ("Chatbot: no invented amounts", chat_rows["doses"]),
        ("Chatbot: off-topic questions", chat_rows["no_answer"]),
        ("Chatbot: Urdu and Roman Urdu", chat_rows["local"]),
    ):
        out.append(f"### {title}")
        out.append("")
        out.append(table(rows))
        out.append("")

    out.append("## Not tested here")
    out.append("")
    out.append("- The pill photo model. It needs a trained model, see docs/PILL_MODEL.md. Report its validation accuracy once trained.")
    out.append("- Real lab reports and real prescriptions. The images above are made on a computer, so real photos will be harder.")
    out.append("- The drug data itself. It is a starter set and must be checked against a public drug dataset before real use.")
    out.append("")

    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "RESULTS.md").write_text("\n".join(out), encoding="utf-8")
    (ROOT / "docs" / "results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    failures = [r for rows in (interactions, negatives, duplicates, profile, profile_neg, lab_rows, lab_neg, *chat_rows.values()) for r in rows if not r["ok"]]
    for row in failures:
        print("FAIL", row["case"], row["expected"], row["found"])
    shutil.rmtree(workdir, ignore_errors=True)


if __name__ == "__main__":
    main()
