from app.services.drugs import search_drugs
from app.services.interactions import count_by_severity, safety_score
from app.services.overview import build_overview


def test_demo_patient_overview(conn):
    data = build_overview(conn, 1)
    assert data["patient"]["name"] == "Demo Patient"
    assert data["stats"]["medicines"] == 5
    assert data["severity_counts"] == {"major": 3, "moderate": 9, "minor": 1}
    assert data["stats"]["alerts"] == 13
    assert data["stats"]["safety_score"] == 25
    assert data["score"]["label"] == "High risk"
    assert "Voltaren" in data["score"]["reason"]
    assert [o["key"] for o in data["organs"]] == ["kidney", "liver", "stomach"]


def test_alerts_are_sorted_most_severe_first(conn):
    data = build_overview(conn, 1)
    order = [alert["severity"] for alert in data["alerts"]]
    ranks = {"major": 0, "moderate": 1, "minor": 2}
    assert [ranks[level] for level in order] == sorted(ranks[level] for level in order)
    assert order[:3] == ["major", "major", "major"]
    top = data["alerts"][0]
    assert set(top["medicines"]) == {"Voltaren", "Coumadin"}
    assert top["confidence"] in {"High", "Medium"}


def test_doses_are_sorted_by_time(conn):
    doses = build_overview(conn, 1)["doses"]
    times = [d["time"] for d in doses]
    assert times == sorted(times)
    assert len(doses) == 7


def test_unknown_patient_returns_none(conn):
    assert build_overview(conn, 999) is None


def test_safety_score_bands():
    assert safety_score({"major": 0, "moderate": 0, "minor": 0})["label"] == "Good"
    assert safety_score({"major": 0, "moderate": 2, "minor": 0})["value"] == 75
    assert safety_score({"major": 2, "moderate": 5, "minor": 1})["label"] == "High risk"
    assert 0 < safety_score({"major": 9, "moderate": 9, "minor": 9})["value"] < 20


def test_count_by_severity():
    alerts = [{"severity": "major"}, {"severity": "minor"}, {"severity": "minor"}]
    assert count_by_severity(alerts) == {"major": 1, "moderate": 0, "minor": 2}


def test_drug_search_finds_brand_and_salt(conn):
    by_brand = search_drugs(conn, "pana")
    assert by_brand and by_brand[0]["brand"] == "Panadol"
    by_salt = search_drugs(conn, "diclofenac")
    assert {r["brand"] for r in by_salt} >= {"Voltaren", "Olfen"}
    assert search_drugs(conn, "   ") == []
