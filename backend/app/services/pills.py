import json
import os
from pathlib import Path

import numpy as np

from app.config import BASE_DIR
from app.services.drugs import search_drugs
from app.services.ocr import read_lines, tesseract_available
from app.services.prescription import read_prescription

MODEL_PATH = Path(os.getenv("MEDILENS_PILL_MODEL", BASE_DIR / "models" / "pill_mobilenet.onnx"))
LABELS_PATH = Path(os.getenv("MEDILENS_PILL_LABELS", BASE_DIR / "models" / "pill_labels.json"))
MIN_CONFIDENCE = float(os.getenv("MEDILENS_PILL_MIN_CONFIDENCE", "0.6"))

MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)
SIZE = 224
RESIZE = 256


class PillModel:
    def __init__(self, session, labels):
        self.session = session
        self.labels = labels
        self.input_name = session.get_inputs()[0].name

    def predict(self, image, top_k=3):
        batch = preprocess(image)[None, ...]
        logits = np.asarray(self.session.run(None, {self.input_name: batch})[0])[0]
        shifted = logits - logits.max()
        probabilities = np.exp(shifted) / np.exp(shifted).sum()
        order = np.argsort(-probabilities)[:top_k]
        return [{"label": self.labels[i], "probability": round(float(probabilities[i]), 4)} for i in order]


_cache = {"model": None, "loaded": False}


def preprocess(image):
    width, height = image.size
    scale = RESIZE / min(width, height)
    resized = image.convert("RGB").resize((max(SIZE, round(width * scale)), max(SIZE, round(height * scale))))
    left = (resized.width - SIZE) // 2
    top = (resized.height - SIZE) // 2
    cropped = resized.crop((left, top, left + SIZE, top + SIZE))
    array = np.asarray(cropped, dtype=np.float32) / 255.0
    array = (array - MEAN) / STD
    return array.transpose(2, 0, 1).astype(np.float32)


def load_model():
    if _cache["loaded"]:
        return _cache["model"]
    _cache["loaded"] = True
    if not (MODEL_PATH.exists() and LABELS_PATH.exists()):
        return None
    try:
        import onnxruntime

        labels = json.loads(LABELS_PATH.read_text(encoding="utf-8"))
        session = onnxruntime.InferenceSession(str(MODEL_PATH), providers=["CPUExecutionProvider"])
        _cache["model"] = PillModel(session, labels)
    except Exception:
        _cache["model"] = None
    return _cache["model"]


def reset_cache():
    _cache["model"] = None
    _cache["loaded"] = False


def status():
    model = load_model()
    return {
        "model_available": model is not None,
        "classes": len(model.labels) if model else 0,
        "ocr_available": tesseract_available(),
        "min_confidence": MIN_CONFIDENCE,
    }


def identify(conn, image, model=None):
    model = model or load_model()
    result = {"model_available": model is not None, "predictions": [], "text_matches": [], "needs_confirmation": True}

    confident_model = False
    if model is not None:
        for item in model.predict(image):
            item["matches"] = search_drugs(conn, item["label"], 5)
            result["predictions"].append(item)
        confident_model = bool(result["predictions"]) and result["predictions"][0]["probability"] >= MIN_CONFIDENCE

    confident_text = False
    if tesseract_available():
        found = read_prescription(conn, read_lines(image))
        result["text_matches"] = found["candidates"][:5]
        confident_text = any(not c["needs_confirmation"] for c in result["text_matches"])

    result["needs_confirmation"] = not (confident_model or confident_text)
    return result
