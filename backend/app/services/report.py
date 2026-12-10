import io
from datetime import datetime, timezone
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import HRFlowable, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.services.labs import get_labs, lab_summary
from app.services.medicines import medicine_view
from app.services.organs import compute_organs
from app.services.overview import load_medicines, load_patient
from app.services.safety import collect_alerts
from app.services.score import final_score

BLUE = colors.HexColor("#2563eb")
INK = colors.HexColor("#0f172a")
MUTED = colors.HexColor("#64748b")
LINE = colors.HexColor("#dbe3ef")
ZEBRA = colors.HexColor("#f4f7fb")
SEVERITY_COLORS = {
    "major": colors.HexColor("#dc2626"),
    "moderate": colors.HexColor("#d97706"),
    "minor": colors.HexColor("#16a34a"),
}
LEVEL_COLORS = {"low": SEVERITY_COLORS["minor"], "moderate": SEVERITY_COLORS["moderate"], "high": SEVERITY_COLORS["major"]}
STATUS_COLORS = {"normal": SEVERITY_COLORS["minor"], "low": SEVERITY_COLORS["moderate"], "high": SEVERITY_COLORS["major"]}
KIND_WORDS = {
    "interaction": "Interaction",
    "duplicate": "Duplicate",
    "profile": "Profile check",
    "lab": "Lab result",
}
PAGE_WIDTH, PAGE_HEIGHT = A4
MARGIN = 16 * mm
CONTENT_WIDTH = PAGE_WIDTH - 2 * MARGIN

DISCLAIMER = "MEDILENS is a safety helper. It does not diagnose or prescribe and does not replace a doctor or pharmacist."


def clean(text):
    value = "" if text is None else str(text)
    return escape(value.encode("latin-1", "replace").decode("latin-1"))


def build_styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("title", parent=base["Title"], fontName="Helvetica-Bold", fontSize=22, leading=26, textColor=colors.white, alignment=0),
        "subtitle": ParagraphStyle("subtitle", parent=base["Normal"], fontName="Helvetica", fontSize=10, leading=14, textColor=colors.HexColor("#dbe8ff")),
        "h1": ParagraphStyle("h1", parent=base["Heading1"], fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=INK, spaceBefore=4, spaceAfter=2),
        "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=12, leading=16, textColor=BLUE, spaceBefore=14, spaceAfter=4),
        "body": ParagraphStyle("body", parent=base["Normal"], fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=INK),
        "muted": ParagraphStyle("muted", parent=base["Normal"], fontName="Helvetica", fontSize=8.5, leading=12, textColor=MUTED),
        "cell": ParagraphStyle("cell", parent=base["Normal"], fontName="Helvetica", fontSize=8.5, leading=11.5, textColor=INK),
        "cellb": ParagraphStyle("cellb", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=8.5, leading=11.5, textColor=INK),
        "head": ParagraphStyle("head", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=colors.white),
        "score": ParagraphStyle("score", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=30, leading=34, alignment=TA_CENTER),
        "scorelabel": ParagraphStyle("scorelabel", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=10, leading=13, alignment=TA_CENTER),
        "bullet": ParagraphStyle("bullet", parent=base["Normal"], fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=INK, leftIndent=12, bulletIndent=0, spaceAfter=3),
    }


def coloured(text, colour, style):
    return Paragraph(f'<font color="{colour.hexval().replace("0x", "#")}"><b>{clean(text)}</b></font>', style)


def data_table(header, rows, widths, styles):
    head = [Paragraph(clean(label), styles["head"]) for label in header]
    table = Table([head] + rows, colWidths=[CONTENT_WIDTH * share for share in widths], repeatRows=1)
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
        ("BOX", (0, 0), (-1, -1), 0.4, LINE),
    ]
    for index in range(1, len(rows) + 1):
        if index % 2 == 0:
            commands.append(("BACKGROUND", (0, index), (-1, index), ZEBRA))
    table.setStyle(TableStyle(commands))
    return table


def section(title, styles):
    return [Paragraph(clean(title), styles["h2"]), HRFlowable(width="100%", thickness=0.6, color=LINE, spaceAfter=6)]


def collect_profile(conn, patient_id):
    patient = load_patient(conn, patient_id)
    medicines = load_medicines(conn, patient_id)
    alerts = collect_alerts(conn, patient, medicines)
    organs = compute_organs(conn, patient, medicines)
    score = final_score(alerts, organs)
    labs = get_labs(conn, patient_id)
    view = medicine_view(conn, patient_id)
    return {
        "patient": patient,
        "medicines": view["medicines"] if view else [],
        "alerts": alerts,
        "organs": organs,
        "score": score,
        "labs": labs,
        "lab_summary": lab_summary(labs),
    }


def build_suggestions(profile):
    items = []
    seen = set()

    def add(text):
        key = text.strip().lower()
        if key and key not in seen:
            seen.add(key)
            items.append(text.strip())

    grouped = {}
    for severity in ("major", "moderate"):
        for alert in profile["alerts"]:
            if alert["severity"] == severity and alert.get("advice"):
                labels = grouped.setdefault(alert["advice"].strip(), [])
                label = " + ".join(alert["medicines"])
                if label not in labels:
                    labels.append(label)
    for advice, labels in grouped.items():
        add(f"{'; '.join(labels)}: {advice}")
    for organ in profile["organs"]:
        if organ["level"] != "low":
            add(f"{organ['label']} ({organ['percent']}%, {organ['level']} load): {organ['advice']['en']}")
    for lab in profile["labs"]:
        if lab["status"] != "normal":
            add(f"{lab['name']} is {lab['status']} ({lab['value']} {lab['unit']}): {lab['explanation']['en']}")
    add("Take each medicine at the times you set, and do not stop or change a medicine without asking your doctor.")
    add("Show this report to your doctor or pharmacist before you start, stop or change any medicine.")
    return items


def profile_story(profile, styles):
    patient = profile["patient"]
    story = []
    story.append(Paragraph(clean(patient["name"]), styles["h1"]))
    details = [f"Age: {patient['age']}", f"Sex: {patient['sex']}"]
    story.append(Paragraph(clean("   |   ".join(details)), styles["body"]))
    conditions = ", ".join(patient["conditions"]) or "None recorded"
    allergies = ", ".join(patient["allergies"]) or "None recorded"
    story.append(Paragraph(f"<b>Conditions:</b> {clean(conditions)}", styles["body"]))
    story.append(Paragraph(f"<b>Allergies:</b> {clean(allergies)}", styles["body"]))

    score = profile["score"]
    score_colour = LEVEL_COLORS["low"] if score["value"] >= 80 else LEVEL_COLORS["moderate"] if score["value"] >= 50 else LEVEL_COLORS["high"]
    number = Paragraph(f'<font color="{score_colour.hexval().replace("0x", "#")}">{score["value"]}</font>', styles["score"])
    label = Paragraph(f'<font color="{score_colour.hexval().replace("0x", "#")}">{clean(score["label"])}</font>', styles["scorelabel"])
    reason = Paragraph(clean(score["reason"]), styles["body"])
    box = Table([[[number, label], reason]], colWidths=[CONTENT_WIDTH * 0.24, CONTENT_WIDTH * 0.76])
    box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), ZEBRA),
                ("BOX", (0, 0), (-1, -1), 0.5, LINE),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    story.append(Spacer(1, 8))
    story.append(Paragraph("Safety score (out of 100)", styles["muted"]))
    story.append(box)

    story += section("Current medicines", styles)
    if profile["medicines"]:
        rows = []
        for med in profile["medicines"]:
            rows.append(
                [
                    Paragraph(clean(med["brand"]), styles["cellb"]),
                    Paragraph(clean(f"{med['salt']} ({med['drug_class']})"), styles["cell"]),
                    Paragraph(clean(med["strength"]), styles["cell"]),
                    Paragraph(clean(med["dose"]), styles["cell"]),
                    Paragraph(clean(med["frequency"]), styles["cell"]),
                    Paragraph(clean(", ".join(med["times"]) or "-"), styles["cell"]),
                ]
            )
        story.append(data_table(["Medicine", "Active ingredient", "Strength", "Dose", "How often", "Times"], rows, [0.17, 0.27, 0.12, 0.12, 0.17, 0.15], styles))
    else:
        story.append(Paragraph("No medicines added yet.", styles["body"]))

    story += section("Safety alerts", styles)
    if profile["alerts"]:
        rows = []
        for alert in profile["alerts"]:
            rows.append(
                [
                    coloured(alert["severity"].capitalize(), SEVERITY_COLORS[alert["severity"]], styles["cell"]),
                    Paragraph(clean(KIND_WORDS.get(alert["kind"], alert["kind"])), styles["cell"]),
                    Paragraph(clean(" + ".join(alert["medicines"])), styles["cellb"]),
                    Paragraph(clean(alert["effect"]), styles["cell"]),
                    Paragraph(clean(alert.get("advice", "")), styles["cell"]),
                ]
            )
        story.append(data_table(["Level", "Type", "Medicines", "What can happen", "What to do"], rows, [0.1, 0.12, 0.2, 0.31, 0.27], styles))
    else:
        story.append(Paragraph("No safety problems were found for the current medicines.", styles["body"]))

    story += section("Organ load", styles)
    rows = []
    for organ in profile["organs"]:
        causes = ", ".join(f"{c['source']} (+{c['points']})" for c in organ["contributors"][:4]) or "-"
        rows.append(
            [
                Paragraph(clean(organ["label"]), styles["cellb"]),
                coloured(f"{organ['percent']}%  {organ['level'].capitalize()}", LEVEL_COLORS[organ["level"]], styles["cell"]),
                Paragraph(clean(causes), styles["cell"]),
                Paragraph(clean(organ["advice"]["en"]), styles["cell"]),
            ]
        )
    story.append(data_table(["Organ", "Load", "What adds load", "Advice"], rows, [0.13, 0.17, 0.32, 0.38], styles))
    story.append(Spacer(1, 3))
    story.append(Paragraph("A guide, not a diagnosis. Under 35 is low, 35 to 64 is moderate, 65 and above is high.", styles["muted"]))

    story += section("Lab results", styles)
    if profile["labs"]:
        story.append(Paragraph(clean(profile["lab_summary"]["en"]), styles["body"]))
        story.append(Spacer(1, 5))
        rows = []
        for lab in profile["labs"]:
            low, high = lab.get("ref_low"), lab.get("ref_high")
            if low is not None and high is not None:
                reference = f"{low} to {high}"
            elif high is not None:
                reference = f"up to {high}"
            elif low is not None:
                reference = f"{low} and above"
            else:
                reference = "-"
            rows.append(
                [
                    Paragraph(clean(lab["name"]), styles["cellb"]),
                    Paragraph(clean(f"{lab['value']} {lab['unit']}"), styles["cell"]),
                    Paragraph(clean(reference), styles["cell"]),
                    coloured(lab["status"].capitalize(), STATUS_COLORS[lab["status"]], styles["cell"]),
                    Paragraph(clean(lab["explanation"]["en"] if lab["status"] != "normal" else "Within the normal range."), styles["cell"]),
                    Paragraph(clean(lab.get("taken_on") or "-"), styles["cell"]),
                ]
            )
        story.append(data_table(["Test", "Result", "Normal range", "Status", "Meaning", "Date"], rows, [0.17, 0.13, 0.14, 0.1, 0.34, 0.12], styles))
    else:
        story.append(Paragraph("No lab results saved yet.", styles["body"]))

    story += section("Suggestions", styles)
    for text in build_suggestions(profile):
        story.append(Paragraph(clean(text), styles["bullet"], bulletText="•"))
    return story


def header_block(user, generated, styles):
    title = Paragraph("MEDILENS Health Report", styles["title"])
    sub = Paragraph(clean(f"Prepared for {user['name']} ({user['username']})  |  {generated}"), styles["subtitle"])
    block = Table([[[title, Spacer(1, 3), sub]]], colWidths=[CONTENT_WIDTH])
    block.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), BLUE),
                ("LEFTPADDING", (0, 0), (-1, -1), 16),
                ("RIGHTPADDING", (0, 0), (-1, -1), 16),
                ("TOPPADDING", (0, 0), (-1, -1), 16),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 16),
            ]
        )
    )
    return block


def draw_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    canvas.line(MARGIN, 14 * mm, PAGE_WIDTH - MARGIN, 14 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN, 9.5 * mm, DISCLAIMER)
    canvas.drawRightString(PAGE_WIDTH - MARGIN, 9.5 * mm, f"MEDILENS  |  Page {doc.page}")
    canvas.restoreState()


def build_report_pdf(conn, user_row):
    styles = build_styles()
    generated = datetime.now(timezone.utc).strftime("%d %B %Y, %H:%M UTC")
    patient_ids = [row["id"] for row in conn.execute("SELECT id FROM patients WHERE user_id = ? ORDER BY id", (user_row["id"],)).fetchall()]

    story = [header_block(user_row, generated, styles), Spacer(1, 10)]
    if not patient_ids:
        story.append(Paragraph("There are no patient profiles in this account yet.", styles["body"]))
    for position, patient_id in enumerate(patient_ids):
        if position:
            story.append(PageBreak())
        story += profile_story(collect_profile(conn, patient_id), styles)

    story.append(Spacer(1, 14))
    story.append(KeepTogether([HRFlowable(width="100%", thickness=0.6, color=LINE, spaceAfter=6), Paragraph(clean(DISCLAIMER), styles["muted"])]))

    buffer = io.BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=20 * mm,
        title="MEDILENS Health Report",
        author="MEDILENS",
    )
    document.build(story, onFirstPage=draw_footer, onLaterPages=draw_footer)
    return buffer.getvalue()
