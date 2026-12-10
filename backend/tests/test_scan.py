import shutil

import numpy as np
import pytest
from PIL import Image, ImageDraw, ImageFont

from app.services import pills
from app.services.organs import compute_organs, level_for
from app.services.overview import load_medicines, load_patient
from app.services.prescription import read_frequency, read_duration, read_prescription
from app.services.score import final_score
from app.services.safety import collect_alerts


def test_levels():
    assert level_for(10) == "low"
    assert level_for(50) == "moderate"
    assert level_for(80) == "high"


def test_demo_organs(conn):
    patient = load_patient(conn, 1)
    organs = {o["key"]: o for o in compute_organs(conn, patient, load_medicines(conn, 1))}
    assert set(organs) == {"kidney", "liver", "stomach"}
    assert organs["kidney"]["level"] == "high"
    assert organs["kidney"]["percent"] > organs["liver"]["percent"]
    assert any(c["type"] == "lab" for c in organs["kidney"]["contributors"])
    assert all(len(o["advice"]) == 3 for o in organs.values())


def test_organs_drop_without_medicines(fresh):
    patient = load_patient(fresh, 1)
    fresh.execute("DELETE FROM patient_medicines")
    fresh.commit()
    organs = compute_organs(fresh, patient, [])
    assert all(o["percent"] < 65 for o in organs)


def test_score_reason_and_range(conn):
    patient = load_patient(conn, 1)
    medicines = load_medicines(conn, 1)
    alerts = collect_alerts(conn, patient, medicines)
    score = final_score(alerts, compute_organs(conn, patient, medicines))
    assert 0 <= score["value"] <= 100
    assert score["label"] == "High risk"
    assert score["reason"]


def test_score_is_100_with_nothing():
    score = final_score([], [])
    assert score["value"] == 100 and score["label"] == "Good"


@pytest.mark.parametrize(
    "line, times",
    [("1+0+1", 2), ("1+1+1", 3), ("BD", 2), ("TDS", 3), ("OD", 1), ("QID", 4)],
)
def test_frequency(line, times):
    assert len(read_frequency(f"Tab Something {line}")[1]) == times


def test_duration():
    assert read_duration("for 5 days") == 5
    assert read_duration("x 2 weeks") == 14
    assert read_duration("nothing here") is None


def test_prescription_matches_brands(conn):
    found = read_prescription(
        conn,
        [("Tab. Voltaren 50mg 1+0+1 x 5 days", 0.95), ("Cap Zestril 10mg OD", 0.92), ("Syp. Zzzqx", 0.9)],
    )
    brands = {c["brand"] for c in found["candidates"]}
    assert {"Voltaren", "Zestril"} <= brands
    voltaren = next(c for c in found["candidates"] if c["brand"] == "Voltaren")
    assert voltaren["duration_days"] == 5
    assert found["unmatched"]


def test_low_ocr_confidence_asks_to_confirm(conn):
    found = read_prescription(conn, [("Tab Voltaren 50mg BD", 0.4)])
    assert found["candidates"][0]["needs_confirmation"] is True


def test_pill_preprocess_shape():
    array = pills.preprocess(Image.new("RGB", (400, 300), "white"))
    assert array.shape == (3, 224, 224) and array.dtype == np.float32


class FakeInput:
    name = "input"


class FakeSession:
    def __init__(self, logits):
        self.logits = np.array([logits], dtype=np.float32)

    def get_inputs(self):
        return [FakeInput()]

    def run(self, _, feed):
        assert feed["input"].shape == (1, 3, 224, 224)
        return [self.logits]


def test_pill_predict_orders_and_sums(conn):
    model = pills.PillModel(FakeSession([0.1, 5.0, 1.0]), ["Panadol", "Voltaren", "Zestril"])
    top = model.predict(Image.new("RGB", (300, 300)))
    assert top[0]["label"] == "Voltaren"
    assert top[0]["probability"] > top[1]["probability"]


def test_confident_model_needs_no_confirmation(conn):
    model = pills.PillModel(FakeSession([0.0, 9.0, 0.0]), ["Panadol", "Voltaren", "Zestril"])
    result = pills.identify(conn, Image.new("RGB", (300, 300), "white"), model=model)
    assert result["model_available"] is True
    assert result["needs_confirmation"] is False
    assert result["predictions"][0]["matches"]


def test_unsure_model_asks_to_confirm(conn):
    model = pills.PillModel(FakeSession([1.0, 1.1, 1.0]), ["Panadol", "Voltaren", "Zestril"])
    result = pills.identify(conn, Image.new("RGB", (300, 300), "white"), model=model)
    assert result["needs_confirmation"] is True


def test_no_model_status(monkeypatch, tmp_path):
    monkeypatch.setattr(pills, "MODEL_PATH", tmp_path / "none.onnx")
    pills.reset_cache()
    assert pills.status()["model_available"] is False
    pills.reset_cache()


@pytest.mark.skipif(not shutil.which("tesseract"), reason="tesseract not installed")
def test_ocr_reads_synthetic_prescription(conn):
    from app.services.ocr import read_lines

    image = Image.new("RGB", (1000, 400), "white")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 36)
    except OSError:
        pytest.skip("no font")
    draw.text((40, 40), "Tab. Voltaren 50mg 1+0+1 x 5 days", fill="black", font=font)
    draw.text((40, 140), "Cap. Zestril 10mg OD", fill="black", font=font)
    found = read_prescription(conn, read_lines(image))
    assert {"Voltaren", "Zestril"} <= {c["brand"] for c in found["candidates"]}
