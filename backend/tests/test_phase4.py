import pytest

from app import seed
from app.db import connect
from app.services import family, reminders
from app.services.check import check_medicine
from app.services.drugs import search_drugs
from app.services.medicines import add_medicine
from app.services.overview import load_medicines


def brand_id(conn, name):
    return search_drugs(conn, name, 1)[0]["brand_id"]


def test_check_does_not_change_the_database(fresh):
    before = fresh.execute("SELECT COUNT(*) FROM patient_medicines").fetchone()[0]
    check_medicine(fresh, 1, brand_id(fresh, "Brufen"))
    assert fresh.execute("SELECT COUNT(*) FROM patient_medicines").fetchone()[0] == before


def test_check_flags_nsaid_for_kidney_patient(conn):
    result = check_medicine(conn, 1, brand_id(conn, "Brufen"))
    assert result["verdict"]["level"] == "avoid"
    assert result["counts"]["major"] >= 1
    assert {a["kind"] for a in result["alerts"]} >= {"interaction", "lab", "profile"}
    assert result["score"]["after"] <= result["score"]["before"]
    assert all(a["confidence"] in ("High", "Medium") and a["effect"] for a in result["alerts"])


def test_check_allergy_is_major(conn):
    result = check_medicine(conn, 1, brand_id(conn, "Augmentin"))
    assert result["verdict"]["level"] == "avoid"
    assert any("allergic" in a["effect"] for a in result["alerts"])


def test_check_duplicate_salt(conn):
    existing = load_medicines(conn, 1)[0]
    other = conn.execute(
        "SELECT id FROM brands WHERE salt_id = ? AND name != ? LIMIT 1", (existing["salt_id"], existing["brand"])
    ).fetchone()
    if other is None:
        pytest.skip("no second brand for this salt")
    result = check_medicine(conn, 1, other["id"])
    assert any(a["kind"] == "duplicate" for a in result["alerts"])


def test_check_clean_patient_is_ok(fresh):
    pid = family.create_patient(fresh, "Clean", 30, "Female", [], [])
    result = check_medicine(fresh, pid, brand_id(fresh, "Panadol"))
    assert result["verdict"]["level"] == "ok"
    assert result["alerts"] == []
    assert result["confidence"] == "Medium"
    assert result["alternatives"] == []


def test_check_organ_before_after_shape(conn):
    result = check_medicine(conn, 1, brand_id(conn, "Brufen"))
    assert [o["key"] for o in result["organs"]] == ["kidney", "liver", "stomach"]
    for organ in result["organs"]:
        assert organ["change"] == organ["after"] - organ["before"]
    stomach = next(o for o in result["organs"] if o["key"] == "stomach")
    assert stomach["change"] > 0


def test_check_unknown_inputs(conn):
    with pytest.raises(LookupError):
        check_medicine(conn, 1, 999999)
    with pytest.raises(LookupError):
        check_medicine(conn, 999, 1)


def test_alternatives_have_no_alerts(fresh):
    pid = family.create_patient(fresh, "Ali", 40, "Male", [], ["Aspirin"])
    result = check_medicine(fresh, pid, brand_id(fresh, "Disprin"))
    for option in result["alternatives"]:
        again = check_medicine(fresh, pid, option["brand_id"])
        assert again["alerts"] == []


def test_create_and_list_patients(fresh):
    pid = family.create_patient(fresh, "  Ayesha  Khan ", 8, "Female", ["Asthma", "asthma", ""], ["Penicillin"])
    listed = {p["id"]: p for p in family.list_patients(fresh)}
    assert listed[pid]["name"] == "Ayesha Khan"
    assert listed[pid]["conditions"] == ["Asthma"]
    assert listed[pid]["medicine_count"] == 0
    assert listed[1]["major_alerts"] >= 1


@pytest.mark.parametrize(
    "args",
    [
        ("", 30, "Male", [], []),
        ("A", -1, "Male", [], []),
        ("A", 130, "Male", [], []),
        ("A", 30, "Robot", [], []),
        ("A", 30, "Male", ["x" * 61], []),
        ("A", 30, "Male", [], [str(i) for i in range(16)]),
    ],
)
def test_create_patient_validation(fresh, args):
    with pytest.raises(ValueError):
        family.create_patient(fresh, *args)


def test_delete_patient_rules(fresh):
    with pytest.raises(ValueError):
        family.delete_patient(fresh, 1)
    pid = family.create_patient(fresh, "Temp", 20, "Male", [], [])
    add_medicine(fresh, pid, brand_id(fresh, "Panadol"), "500 mg", "Once daily", ["08:00"])
    family.delete_patient(fresh, pid)
    assert fresh.execute("SELECT COUNT(*) FROM patient_medicines WHERE patient_id = ?", (pid,)).fetchone()[0] == 0
    with pytest.raises(LookupError):
        family.delete_patient(fresh, pid)


def test_profiles_have_separate_medicines_and_labs(fresh):
    pid = family.create_patient(fresh, "Other", 50, "Male", [], [])
    assert load_medicines(fresh, pid) == []
    assert fresh.execute("SELECT COUNT(*) FROM lab_results WHERE patient_id = ?", (pid,)).fetchone()[0] == 0


def test_schedule_lists_every_dose(conn):
    data = reminders.schedule(conn, 1, "2026-12-01")
    assert data["total"] == conn.execute("SELECT COUNT(*) FROM dose_times").fetchone()[0]
    assert data["taken"] == 0
    assert [d["time"] for d in data["doses"]] == sorted(d["time"] for d in data["doses"])


def test_mark_and_unmark_dose(fresh):
    first = reminders.schedule(fresh, 1, "2026-12-01")["doses"][0]
    reminders.mark_dose(fresh, 1, first["pm_id"], first["original_time"], "2026-12-01", True)
    assert reminders.schedule(fresh, 1, "2026-12-01")["taken"] == 1
    assert reminders.schedule(fresh, 1, "2026-12-02")["taken"] == 0
    reminders.mark_dose(fresh, 1, first["pm_id"], first["original_time"], "2026-12-01", True)
    assert reminders.schedule(fresh, 1, "2026-12-01")["taken"] == 1
    reminders.mark_dose(fresh, 1, first["pm_id"], first["original_time"], "2026-12-01", False)
    assert reminders.schedule(fresh, 1, "2026-12-01")["taken"] == 0


def test_mark_dose_validation(fresh):
    with pytest.raises(LookupError):
        reminders.mark_dose(fresh, 1, 9999, "08:00", "2026-12-01", True)
    first = reminders.schedule(fresh, 1)["doses"][0]
    with pytest.raises(LookupError):
        reminders.mark_dose(fresh, 1, first["pm_id"], "03:33", "2026-12-01", True)
    with pytest.raises(ValueError):
        reminders.mark_dose(fresh, 1, first["pm_id"], first["original_time"], "01/12/2026", True)


@pytest.mark.parametrize(
    "count, expected",
    [(0, []), (1, ["18:00"]), (2, ["18:00", "05:00"]), (3, ["18:00", "23:30", "05:00"])],
)
def test_ramadan_times(count, expected):
    assert reminders.ramadan_times(count, "05:00", "18:00") == expected


def test_ramadan_mode_changes_times_not_data(fresh):
    original = reminders.schedule(fresh, 1)
    reminders.save_settings(fresh, 1, True, "05:00", "18:00")
    ramadan = reminders.schedule(fresh, 1)
    assert ramadan["settings"]["ramadan"] is True
    assert ramadan["total"] == original["total"]
    assert {d["time"] for d in ramadan["doses"]} <= {"18:00", "23:30", "05:00"}
    assert {d["original_time"] for d in ramadan["doses"]} == {d["original_time"] for d in original["doses"]}
    assert "Coumadin" in ramadan["ramadan_review"] or "Glucophage" in ramadan["ramadan_review"]
    reminders.save_settings(fresh, 1, False, "05:00", "18:00")
    assert [d["time"] for d in reminders.schedule(fresh, 1)["doses"]] == [d["time"] for d in original["doses"]]


@pytest.mark.parametrize(
    "suhoor, iftar",
    [("5:00", "18:00"), ("05:00", "25:00"), ("18:00", "05:00")],
)
def test_ramadan_settings_validation(fresh, suhoor, iftar):
    with pytest.raises(ValueError):
        reminders.save_settings(fresh, 1, True, suhoor, iftar)


def test_old_database_is_rebuilt(tmp_path, monkeypatch):
    path = tmp_path / "old.db"
    seed.build_database(path)
    conn = connect(path)
    conn.execute("PRAGMA user_version = 1")
    conn.execute("DELETE FROM patient_medicines")
    conn.commit()
    conn.close()
    monkeypatch.setattr(seed, "DB_PATH", path)
    seed.ensure_database()
    conn = connect(path)
    assert conn.execute("SELECT COUNT(*) FROM patient_medicines").fetchone()[0] == 5
    conn.close()


def test_update_medicine(fresh):
    from app.services.medicines import update_medicine

    first = load_medicines(fresh, 1)[0]
    update_medicine(fresh, 1, first["pm_id"], "75 mg", "Twice daily", ["07:00", "19:00", "07:00"])
    changed = load_medicines(fresh, 1)[0]
    assert changed["dose"] == "75 mg" and changed["frequency"] == "Twice daily"
    times = [r[0] for r in fresh.execute("SELECT time_of_day FROM dose_times WHERE patient_medicine_id = ? ORDER BY 1", (first["pm_id"],))]
    assert times == ["07:00", "19:00"]
    assert changed["brand_id"] == first["brand_id"]


@pytest.mark.parametrize("dose, frequency, times", [("", "Daily", []), ("1", "", []), ("1", "Daily", ["25:00"]), ("1", "Daily", ["08:00"] * 9)])
def test_update_medicine_validation(fresh, dose, frequency, times):
    from app.services.medicines import update_medicine

    with pytest.raises(ValueError):
        update_medicine(fresh, 1, load_medicines(fresh, 1)[0]["pm_id"], dose, frequency, times)


def test_update_medicine_other_patient(fresh):
    from app.services.medicines import update_medicine

    pid = family.create_patient(fresh, "Other", 30, "Male", [], [])
    with pytest.raises(LookupError):
        update_medicine(fresh, pid, load_medicines(fresh, 1)[0]["pm_id"], "1", "Daily", [])


def test_update_patient_changes_alerts(fresh):
    from app.services.overview import load_patient
    from app.services.safety import collect_alerts

    family.update_patient(fresh, 1, "Renamed", 30, "Female", ["Asthma"], [])
    patient = load_patient(fresh, 1)
    assert patient["name"] == "Renamed" and patient["age"] == 30 and patient["sex"] == "Female"
    assert patient["conditions"] == ["Asthma"] and patient["allergies"] == []
    assert not any("allergic" in a["effect"] for a in collect_alerts(fresh, patient, load_medicines(fresh, 1)))


def test_update_patient_validation(fresh):
    with pytest.raises(LookupError):
        family.update_patient(fresh, 99, "X", 30, "Male", [], [])
    with pytest.raises(ValueError):
        family.update_patient(fresh, 1, "", 30, "Male", [], [])
