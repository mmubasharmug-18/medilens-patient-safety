import pytest

from app.services.drugs import match_drugs, same_salt_brands
from app.services.graph import build_graph
from app.services.medicines import add_medicine, medicine_view, remove_medicine
from app.services.overview import load_medicines, load_patient
from app.services.safety import collect_alerts, find_duplicates


def brand_id(conn, name):
    return conn.execute("SELECT id FROM brands WHERE name = ?", (name,)).fetchone()["id"]


@pytest.fixture()
def working(conn, tmp_path):
    from app.db import connect
    from app.seed import build_database

    path = build_database(tmp_path / "work.db")
    connection = connect(path)
    yield connection
    connection.close()


def test_two_brands_same_salt_are_flagged(working):
    assert find_duplicates(working, load_medicines(working, 1)) == []
    add_medicine(working, 1, brand_id(working, "Olfen"), "50 mg", "Daily", ["09:00"])
    duplicates = find_duplicates(working, load_medicines(working, 1))
    assert len(duplicates) == 1
    assert set(duplicates[0]["medicines"]) == {"Voltaren", "Olfen"}
    assert duplicates[0]["salts"] == ["Diclofenac"]
    assert duplicates[0]["severity"] == "major"


def test_duplicate_shows_in_medicine_view(working):
    add_medicine(working, 1, brand_id(working, "Olfen"), "50 mg", "Daily", [])
    view = medicine_view(working, 1)
    voltaren = next(m for m in view["medicines"] if m["brand"] == "Voltaren")
    assert voltaren["duplicate_with"] == ["Olfen"]
    assert voltaren["top_severity"] == "major"


def test_remove_medicine(working):
    pm = add_medicine(working, 1, brand_id(working, "Panadol"), "500 mg", "Twice daily", ["08:00", "20:00"])
    assert remove_medicine(working, 1, pm) is True
    assert remove_medicine(working, 1, pm) is False
    left = working.execute("SELECT COUNT(*) FROM dose_times WHERE patient_medicine_id = ?", (pm,)).fetchone()[0]
    assert left == 0


@pytest.mark.parametrize(
    "dose, frequency, times",
    [("", "Daily", []), ("1 tablet", "", []), ("1 tablet", "Daily", ["8am"]), ("1 tablet", "Daily", ["24:00"])],
)
def test_add_validation(working, dose, frequency, times):
    with pytest.raises(ValueError):
        add_medicine(working, 1, brand_id(working, "Panadol"), dose, frequency, times)


def test_add_unknown_brand_or_patient(working):
    with pytest.raises(LookupError):
        add_medicine(working, 1, 999999, "1", "Daily", [])
    with pytest.raises(LookupError):
        add_medicine(working, 99, brand_id(working, "Panadol"), "1", "Daily", [])


def test_penicillin_allergy_blocks_amoxicillin(working):
    add_medicine(working, 1, brand_id(working, "Augmentin"), "625 mg", "Twice daily", [])
    patient = load_patient(working, 1)
    alerts = collect_alerts(working, patient, load_medicines(working, 1))
    hit = [a for a in alerts if a["kind"] == "profile" and a["medicines"] == ["Augmentin"]]
    assert hit and hit[0]["severity"] == "major"
    assert hit[0]["context"] == "Allergy: Penicillin"


def test_kidney_condition_flags_nsaid(conn):
    patient = load_patient(conn, 1)
    alerts = collect_alerts(conn, patient, load_medicines(conn, 1))
    kidney = [a for a in alerts if a["kind"] == "profile" and a["medicines"] == ["Voltaren"] and "kidney" in a["context"].lower()]
    assert kidney and kidney[0]["severity"] == "major"


def test_age_rule(conn):
    patient = load_patient(conn, 1)
    patient["age"] = 70
    patient["conditions"] = []
    alerts = collect_alerts(conn, patient, load_medicines(conn, 1))
    assert any(a["context"] == "Age 70" and a["medicines"] == ["Voltaren"] for a in alerts)
    patient["age"] = 40
    alerts = collect_alerts(conn, patient, load_medicines(conn, 1))
    assert not any(a["context"].startswith("Age") for a in alerts)


def test_graph_shape(conn):
    graph = build_graph(conn, 1)
    assert len(graph["nodes"]) == 5
    assert len(graph["edges"]) == 4
    assert all(e["source"] != e["target"] for e in graph["edges"])
    ids = {n["id"] for n in graph["nodes"]}
    assert all(e["source"] in ids and e["target"] in ids for e in graph["edges"])
    assert graph["summary"]["severity_counts"] == {"major": 1, "moderate": 2, "minor": 1}
    assert {a["kind"] for a in graph["profile_alerts"]} == {"profile", "lab"}
    assert build_graph(conn, 999) is None


def test_match_exact_and_fuzzy(conn):
    assert match_drugs(conn, "voltaren")["fuzzy"] is False
    fuzzy = match_drugs(conn, "panadoll")
    assert fuzzy["fuzzy"] is True and fuzzy["results"][0]["brand"] == "Panadol"
    assert match_drugs(conn, "zzzzqqqq") == {"results": [], "fuzzy": False}


def test_same_salt_brands(conn):
    salt = conn.execute("SELECT salt_id FROM brands WHERE name = 'Panadol'").fetchone()["salt_id"]
    names = same_salt_brands(conn, salt, "Panadol")
    assert "Calpol" in names and "Panadol" not in names
