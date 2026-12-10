import re

import pytest

from app.services import labs
from app.services.lab_catalog import GENERIC_TEXT, TESTS
from app.services.overview import load_medicines, load_patient
from app.services.safety import collect_alerts

ARABIC = re.compile(r"[؀-ۿ]")

REPORT = """
PATIENT LAB REPORT  Date 12-11-2026
Creatinine 1.6 mg/dL 0.7 - 1.3 H
Blood Urea 58 mg/dl (15-45)
eGFR 52 mL/min/1.73 m2
SGPT (ALT) 62 U/L 7 - 56
AST (SGOT) 38 U/L 10-40
Hemoglobin (Hb) 11.2 g/dL (13.5-17.5)
HbA1c 8.1 %
Total Cholesterol 245 mg/dl < 200
HDL Cholesterol 38 mg/dl > 40
Platelet Count 250000 /uL 150000 - 450000
Total Leucocyte Count 7,500 /cumm 4000 - 11000
Bilirubin Direct 0.2 mg/dl
Total Bilirubin 0.9 mg/dL
Potassium 5.6 mmol/L 3.5 - 5.0
Albumin/Globulin Ratio 1.2
1. Sodium 138 mmol/L
Cholesterol/HDL ratio 5.2
"""


def by_test(rows):
    return {row["test"]: row for row in rows}


def test_parse_finds_the_right_tests():
    rows = by_test(labs.parse_text(REPORT))
    assert set(rows) == {
        "creatinine", "urea", "egfr", "alt", "ast", "hemoglobin", "hba1c", "cholesterol", "hdl",
        "platelets", "wbc", "bilirubin", "potassium", "sodium",
    }


def test_parse_values_and_ranges():
    rows = by_test(labs.parse_text(REPORT))
    assert rows["creatinine"]["value"] == 1.6
    assert (rows["creatinine"]["ref_low"], rows["creatinine"]["ref_high"]) == (0.7, 1.3)
    assert rows["bilirubin"]["value"] == 0.9
    assert rows["cholesterol"]["ref_high"] == 200
    assert rows["hdl"]["ref_low"] == 40
    assert rows["egfr"]["value"] == 52


def test_parse_scales_platelets_and_wbc():
    rows = by_test(labs.parse_text(REPORT))
    assert rows["platelets"]["value"] == 250
    assert rows["platelets"]["ref_low"] == 150
    assert rows["wbc"]["value"] == 7.5
    assert rows["wbc"]["ref_high"] == 11


def test_parse_ignores_ratios_and_direct_bilirubin():
    tests = {row["test"] for row in labs.parse_text("Bilirubin Direct 0.2\nCholesterol/HDL ratio 5.2")}
    assert tests == set()


def test_implausible_value_needs_confirmation():
    row = labs.parse_line("Creatinine 160 mg/dL")
    assert row["needs_confirmation"] is True


def test_low_ocr_confidence_needs_confirmation():
    row = labs.parse_line("Creatinine 1.6 mg/dL", confidence=0.6)
    assert row["needs_confirmation"] is True
    assert labs.parse_line("Creatinine 1.6 mg/dL", confidence=0.95)["needs_confirmation"] is False


@pytest.mark.parametrize(
    "test, value, sex, status",
    [
        ("creatinine", 1.6, "Male", "high"),
        ("creatinine", 1.2, "Female", "high"),
        ("creatinine", 1.2, "Male", "normal"),
        ("hemoglobin", 12.4, "Male", "low"),
        ("hemoglobin", 12.4, "Female", "normal"),
        ("potassium", 5.6, None, "high"),
        ("potassium", 3.0, None, "low"),
        ("egfr", 45, None, "low"),
        ("egfr", 95, None, "normal"),
        ("cholesterol", 245, None, "high"),
        ("cholesterol", 150, None, "normal"),
        ("hdl", 35, "Male", "low"),
        ("hdl", 45, "Female", "low"),
        ("glucose_fasting", 55, None, "low"),
        ("platelets", 90, None, "low"),
    ],
)
def test_classification(test, value, sex, status):
    assert labs.classify(test, value, sex)["status"] == status


def test_report_range_overrides_standard_range():
    assert labs.classify("creatinine", 1.4, "Male", ref_low=0.5, ref_high=1.5)["status"] == "normal"


def test_inr_uses_warfarin_target():
    assert labs.classify("inr", 2.6, "Male")["status"] == "high"
    assert labs.classify("inr", 2.6, "Male", on_warfarin=True)["status"] == "normal"
    assert labs.classify("inr", 3.8, "Male", on_warfarin=True)["status"] == "high"


def test_degree_mild_and_marked():
    assert labs.classify("creatinine", 1.5, "Male")["degree"] == "mild"
    assert labs.classify("creatinine", 3.5, "Male")["degree"] == "marked"


def test_gauge_marker_follows_value():
    low = labs.classify("potassium", 2.5)["gauge"]
    high = labs.classify("potassium", 6.5)["gauge"]
    assert low["marker"] < low["zone_start"]
    assert high["marker"] > high["zone_end"]


def test_every_test_has_urdu_and_roman_text():
    for entry in TESTS:
        assert ARABIC.search(entry["name_ur"])
        for status, texts in entry["texts"].items():
            assert status in ("high", "low")
            assert len(texts) == 3 and all(texts)
            assert ARABIC.search(texts[1])
            assert not ARABIC.search(texts[2])
    for texts in GENERIC_TEXT.values():
        assert ARABIC.search(texts[1])


def test_generic_text_used_when_no_specific_text():
    result = labs.classify("urea", 20)
    assert result["status"] == "normal"
    low = labs.classify("urea", 5)
    assert low["explanation"]["en"] == GENERIC_TEXT["low"][0]


def test_demo_labs_loaded(conn):
    results = by_test(labs.get_labs(conn, 1))
    assert results["creatinine"]["status"] == "high"
    assert results["inr"]["status"] == "normal"
    assert results["potassium"]["status"] == "normal"
    summary = labs.lab_summary(list(results.values()))
    assert summary["flagged"] >= 4
    assert ARABIC.search(summary["ur"])


def test_save_replaces_and_delete(fresh):
    labs.save_labs(fresh, 1, [{"test": "potassium", "value": 5.8}], "2026-12-01")
    row = by_test(labs.get_labs(fresh, 1))["potassium"]
    assert row["value"] == 5.8 and row["status"] == "high" and row["taken_on"] == "2026-12-01"
    assert labs.delete_lab(fresh, 1, "potassium") is True
    assert labs.delete_lab(fresh, 1, "potassium") is False


@pytest.mark.parametrize(
    "rows, taken_on",
    [
        ([], None),
        ([{"test": "unknown", "value": 1}], None),
        ([{"test": "creatinine", "value": 900}], None),
        ([{"test": "creatinine", "value": 1.2}], "12/11/2026"),
    ],
)
def test_save_validation(fresh, rows, taken_on):
    with pytest.raises(ValueError):
        labs.save_labs(fresh, 1, rows, taken_on)


def test_save_unknown_patient(fresh):
    with pytest.raises(LookupError):
        labs.save_labs(fresh, 99, [{"test": "creatinine", "value": 1.2}])


def test_high_creatinine_flags_diclofenac(conn):
    patient = load_patient(conn, 1)
    alerts = collect_alerts(conn, patient, load_medicines(conn, 1))
    hit = [a for a in alerts if a["kind"] == "lab" and a["medicines"] == ["Voltaren"] and a["severity"] == "major"]
    assert hit
    assert "Creatinine" in hit[0]["context"]
    assert "eGFR" in hit[0]["context"]


def test_high_potassium_flags_ace_inhibitor(fresh):
    labs.save_labs(fresh, 1, [{"test": "potassium", "value": 5.9}])
    patient = load_patient(fresh, 1)
    alerts = collect_alerts(fresh, patient, load_medicines(fresh, 1))
    hit = [a for a in alerts if a["kind"] == "lab" and a["medicines"] == ["Zestril"] and a["context"].startswith("Potassium")]
    assert hit and hit[0]["severity"] == "major"


def test_normal_labs_raise_no_lab_alerts(fresh):
    fresh.execute("DELETE FROM lab_results")
    fresh.commit()
    labs.save_labs(fresh, 1, [{"test": "creatinine", "value": 1.0}, {"test": "potassium", "value": 4.2}])
    patient = load_patient(fresh, 1)
    alerts = collect_alerts(fresh, patient, load_medicines(fresh, 1))
    assert not [a for a in alerts if a["kind"] == "lab"]


def test_comment_lines_are_not_read_as_results():
    from app.services.labs import parse_line

    assert parse_line("Comments: Platelet count is low. Repeat CBC after 24 hours") is None
    assert parse_line("Note: HbA1c above 6.5% suggests diabetes") is None


def test_hemoglobin_ignores_cell_indices_and_hdl_ignores_non_hdl():
    from app.services.labs import parse_line

    assert parse_line("Mean Corpuscular Hemoglobin (MCH) 28.5 pg 27 - 32")["test"] == "mch"
    assert parse_line("Non-HDL Cholesterol 130 mg/dL")["test"] == "non_hdl"
    assert parse_line("Hemoglobin 13.2 g/dL 12 - 15.5")["test"] == "hemoglobin"


def test_missing_decimal_point_is_recovered_and_flagged():
    from app.services.labs import parse_line

    row = parse_line("Serum Creatinine 21 H mg/dl 0.7 - 1.3")
    assert row["value"] == 2.1
    assert row["needs_confirmation"] is True
    row = parse_line("Serum Creatinine 1.1 mg/dl 0.7 - 1.3")
    assert row["value"] == 1.1
    assert row["needs_confirmation"] is False
    row = parse_line("Fasting Blood Sugar 168 H mg/dl 70 - 100")
    assert row["value"] == 168


def test_extra_tests_from_pakistani_reports_are_detected():
    from app.services.labs import parse_line

    cases = {
        "Mean Corpuscular Hb Concentration (MCHC) 32.4 g/dl 32 - 36": ("mchc", 32.4),
        "Vitamin D (25-OH) 14 L ng/mL 30 - 100": ("vitamin_d", 14.0),
        "Vitamin B12 190 L pg/mL 200 - 900": ("vitamin_b12", 190.0),
        "TSH (Thyroid Stimulating Hormone) 6.8 H uIU/mL 0.4 - 4": ("tsh", 6.8),
        "Gamma GT 64 H U/L 9 - 48": ("ggt", 64.0),
        "Blood Urea Nitrogen (BUN) 36 H mg/dl 7 - 20": ("bun", 36.0),
        "Prothrombin Time (PT) - Patient 42 sec H (11 - 15)": ("pt", 42.0),
        "ESR (Westergren) 18 H mm/1st hr 0 - 15": ("esr", 18.0),
        "Non-HDL Cholesterol 214 H mg/dl < 130": ("non_hdl", 214.0),
    }
    for line, (key, value) in cases.items():
        row = parse_line(line)
        assert row is not None and row["test"] == key and row["value"] == value, line
    assert parse_line("Prothrombin Time (PT) - Control 12.5 sec") is None


def test_real_high_values_are_not_divided_by_ten():
    from app.services.labs import parse_line

    assert parse_line("Alkaline Phosphatase 450 H U/L 44 - 147")["value"] == 450
    assert parse_line("ALT 130 H U/L 7 - 40")["value"] == 130
    assert parse_line("INR 38 H 0.8 - 1.2")["value"] == 3.8


def test_dotted_leader_is_removed_from_a_line_image():
    from PIL import Image, ImageDraw

    from app.services.ocr import remove_leaders

    strip = Image.new("L", (900, 44), 255)
    draw = ImageDraw.Draw(strip)
    draw.rectangle((20, 8, 60, 30), fill=0)
    for x in range(90, 700, 8):
        draw.rectangle((x, 28, x + 2, 30), fill=0)
    draw.rectangle((730, 8, 790, 30), fill=0)
    cleaned = remove_leaders(strip)
    assert cleaned.crop((120, 20, 680, 40)).getextrema() == (255, 255)
    assert cleaned.crop((20, 8, 60, 30)).getextrema()[0] == 0
    assert cleaned.crop((730, 8, 790, 30)).getextrema()[0] == 0


def test_custom_test_needs_a_range_and_is_classified():
    import pytest

    from app.services import labs
    from app.services.labs import classify, custom_key

    assert custom_key("  Vitamin   K2 ") == "custom:Vitamin K2"
    with pytest.raises(ValueError):
        custom_key("a/b")
    info = classify("custom:Vitamin K2", 5, None, 1, 4)
    assert info["status"] == "high"
    assert classify("custom:Vitamin K2", 2, None, 1, 4)["status"] == "normal"
    assert classify("custom:Vitamin K2", 0.5, None, 1, 4)["status"] == "low"
    assert labs.entry_for("custom:X1")["name"] == "X1"


def test_custom_test_saves_and_deletes():
    import sqlite3
    from pathlib import Path

    import pytest

    from app.services import labs

    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript((Path(labs.__file__).parent.parent / "schema.sql").read_text())
    conn.execute("PRAGMA foreign_keys=OFF")
    conn.execute("INSERT INTO patients (id, user_id, name, age, sex) VALUES (1, 1, 'T', 30, 'male')")
    labs.save_labs(conn, 1, [{"test": "custom:Vitamin K2", "value": 5, "unit": "ng/mL", "ref_low": 1, "ref_high": 4}])
    saved = labs.get_labs(conn, 1)
    assert saved[0]["name"] == "Vitamin K2" and saved[0]["status"] == "high"
    with pytest.raises(ValueError):
        labs.save_labs(conn, 1, [{"test": "custom:Z9", "value": 5}])
    assert labs.delete_lab(conn, 1, "custom:Vitamin K2")
