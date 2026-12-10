from app.services import auth, family, medicines
from app.services.labs import save_labs
from app.services.report import build_report_pdf


def make_user(conn):
    auth.create_user(conn, "report_user", "Report User", "a-long-password-1234")
    return conn.execute("SELECT * FROM users WHERE username = ?", ("report_user",)).fetchone()


def test_report_without_profiles_is_a_pdf(fresh):
    user = make_user(fresh)
    data = build_report_pdf(fresh, user)
    assert data.startswith(b"%PDF")


def test_report_with_medicines_and_labs(fresh):
    user = make_user(fresh)
    patient = family.create_patient(fresh, "Report User", 45, "Female", ["Kidney weakness"], [], user_id=user["id"])
    patient_id = patient["id"] if isinstance(patient, dict) else patient
    for brand in ("Voltral", "Brufen"):
        brand_id = fresh.execute("SELECT id FROM brands WHERE name = ?", (brand,)).fetchone()["id"]
        medicines.add_medicine(fresh, patient_id, brand_id, "50 mg", "Twice daily", ["08:00", "20:00"])
    save_labs(fresh, patient_id, [{"test": "creatinine", "value": 1.9, "unit": "mg/dL"}])
    data = build_report_pdf(fresh, user)
    assert data.startswith(b"%PDF")
    assert len(data) > 3000


def test_report_handles_names_outside_latin(fresh):
    user = make_user(fresh)
    family.create_patient(fresh, "علی رضا", 30, "Male", [], [], user_id=user["id"])
    assert build_report_pdf(fresh, user).startswith(b"%PDF")
