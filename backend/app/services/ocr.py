import io
import shutil

from PIL import Image, ImageOps

MAX_BYTES = 10 * 1024 * 1024
MAX_PDF_PAGES = 5
TARGET_WIDTH = 1800


class OcrUnavailable(RuntimeError):
    pass


class BadImage(ValueError):
    pass


def tesseract_available():
    return shutil.which("tesseract") is not None


def load_image(data):
    if len(data) > MAX_BYTES:
        raise BadImage("The file is larger than 10 MB")
    try:
        image = Image.open(io.BytesIO(data))
        image.load()
    except Exception as error:
        raise BadImage("This file is not a readable image") from error
    image = ImageOps.exif_transpose(image)
    return image.convert("RGB")


def text_threshold(array):
    import numpy as np

    low = float(np.percentile(array, 2))
    paper = float(np.percentile(array, 60))
    return low + 0.4 * (paper - low)


def remove_leaders(strip):
    import numpy as np

    array = np.array(strip)
    height, width = array.shape
    if height < 12 or width < 200:
        return strip
    dark = array < text_threshold(array)
    rows = np.where(dark.sum(axis=1) >= 12)[0]
    if len(rows) == 0:
        return strip
    top, bottom = int(rows[0]), int(rows[-1])
    span = bottom - top
    if span < 10:
        return strip
    middle = dark[top + int(span * 0.35) : top + int(span * 0.75) + 1]
    empty = middle.sum(axis=0) <= 2
    cleared = np.zeros(width, dtype=bool)
    minimum = max(60, int(span * 3))
    start = None
    for x in range(width + 1):
        flag = x < width and empty[x]
        if flag and start is None:
            start = x
        elif not flag and start is not None:
            if x - start >= minimum:
                shrink = int(span * 0.5)
                cleared[start + shrink : x - shrink] = True
            start = None
    if not cleared.any():
        return strip
    array = array.copy()
    array[:, cleared] = 255
    return Image.fromarray(array)


def deskew(gray):
    import numpy as np

    small = gray.copy()
    small.thumbnail((700, 900))
    best_angle, best_score = 0.0, -1.0
    for step in range(-16, 17):
        angle = step * 0.25
        turned = small.rotate(angle, resample=Image.BILINEAR, fillcolor=255)
        array = np.array(turned).astype(float)
        dark = (array < text_threshold(array)).sum(axis=1).astype(float)
        score = float(np.var(dark))
        if score > best_score:
            best_angle, best_score = angle, score
    if abs(best_angle) < 0.2:
        return gray
    return gray.rotate(best_angle, resample=Image.BICUBIC, fillcolor=255)


def preprocess(image):
    gray = ImageOps.grayscale(image)
    if gray.width < TARGET_WIDTH:
        factor = min(3.0, TARGET_WIDTH / gray.width)
        gray = gray.resize((int(gray.width * factor), int(gray.height * factor)), Image.LANCZOS)
    gray = ImageOps.autocontrast(gray, cutoff=1)
    try:
        gray = deskew(gray)
    except Exception:
        pass
    return gray


def row_boxes(gray):
    import numpy as np

    array = np.array(gray).astype(float)
    margin = int(array.shape[1] * 0.12)
    inner = array[:, margin : array.shape[1] - margin]
    dark = (inner < text_threshold(array)).sum(axis=1)
    threshold = max(6, inner.shape[1] * 0.004)
    active = dark > threshold
    boxes = []
    start = None
    for y, flag in enumerate(active):
        if flag and start is None:
            start = y
        elif not flag and start is not None:
            if y - start >= 14:
                boxes.append((start, y))
            start = None
    if start is not None and len(active) - start >= 14:
        boxes.append((start, len(active)))
    return [(0, top, gray.width, bottom) for top, bottom in boxes]


def _run(image, mode):
    import pytesseract

    data = pytesseract.image_to_data(image, config=f"--psm {mode}", output_type=pytesseract.Output.DICT)
    grouped = {}
    for index, word in enumerate(data["text"]):
        text = word.strip()
        confidence = float(data["conf"][index])
        if not text or confidence < 0:
            continue
        key = (data["block_num"][index], data["par_num"][index], data["line_num"][index])
        box = (data["left"][index], data["top"][index], data["left"][index] + data["width"][index], data["top"][index] + data["height"][index])
        grouped.setdefault(key, []).append((text, confidence, box))
    lines = []
    for key in sorted(grouped):
        words = grouped[key]
        text = " ".join(w[0] for w in words)
        confidence = sum(w[1] for w in words) / len(words) / 100.0
        box = (min(w[2][0] for w in words), min(w[2][1] for w in words), max(w[2][2] for w in words), max(w[2][3] for w in words))
        lines.append((text, round(confidence, 3), box))
    return lines


def _rescue(image, box, force=False):
    import pytesseract

    left, top, right, bottom = box
    if force:
        left, right = int(image.width * 0.12), int(image.width * 0.88)
    pad = max(4, (bottom - top) // 3)
    strip = image.crop((max(0, left - pad), max(0, top - pad), min(image.width, right + pad), min(image.height, bottom + pad)))
    cleaned = remove_leaders(strip)
    if cleaned is strip and not force:
        return None
    data = pytesseract.image_to_data(cleaned, config="--psm 7", output_type=pytesseract.Output.DICT)
    words = [(w.strip(), float(c)) for w, c in zip(data["text"], data["conf"]) if w.strip() and float(c) >= 0]
    if not words:
        return None
    return " ".join(w for w, _ in words), round(sum(c for _, c in words) / len(words) / 100.0, 3)


def read_lines(image):
    if not tesseract_available():
        raise OcrUnavailable("Tesseract is not installed on this machine")
    prepared = preprocess(image)
    found = _run(prepared, 6)
    if not found:
        found = _run(prepared, 11)
    lines = []
    for box in row_boxes(prepared)[:90]:
        try:
            row = _rescue(prepared, box, force=True)
        except Exception:
            row = None
        if row:
            lines.append(row)
    for text, confidence, box in found:
        lines.append((text, confidence))
        if confidence < 0.75 and (box[2] - box[0]) > 400:
            try:
                extra = _rescue(prepared, box)
            except Exception:
                extra = None
            if extra:
                lines.append(extra)
    return lines


def read_pdf(data):
    if len(data) > MAX_BYTES:
        raise BadImage("The file is larger than 10 MB")
    try:
        import pdfplumber

        pdf = pdfplumber.open(io.BytesIO(data))
    except Exception as error:
        raise BadImage("This file is not a readable PDF") from error

    lines = []
    with pdf:
        for page in pdf.pages[:MAX_PDF_PAGES]:
            text = page.extract_text() or ""
            if len(text.strip()) >= 30:
                lines.extend((line, 0.98) for line in text.splitlines())
                continue
            image = page.to_image(resolution=200).original.convert("RGB")
            lines.extend(read_lines(image))
    return lines


def is_pdf(data):
    return data[:5] == b"%PDF-"
