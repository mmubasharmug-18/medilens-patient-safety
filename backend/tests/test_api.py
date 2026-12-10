import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient

from app.db import connect, get_db
from app.main import app


PASSWORD = "Correct-Horse-Battery-1"


def _override(path):
    def override():
        connection = connect(path)
        try:
            yield connection
        finally:
            connection.close()

    app.dependency_overrides[get_db] = override


def _signed_in(path, username="tester", role="user", own_demo=True):
    from app.services import auth

    conn = connect(path)
    try:
        user_id = auth.create_user(conn, username, username.title(), PASSWORD, role)
        if own_demo:
            conn.execute("UPDATE patients SET user_id = ? WHERE id = 1", (user_id,))
            conn.commit()
    finally:
        conn.close()
    web = TestClient(app)
    reply = web.post("/api/auth/login", json={"username": username, "password": PASSWORD})
    assert reply.status_code == 200
    return web


@pytest.fixture()
def db_file(tmp_path):
    from app.seed import build_database
    from app.services import security

    security.login_limiter.reset()
    security.register_limiter.reset()
    path = build_database(tmp_path / "api.db")
    _override(path)
    yield path
    app.dependency_overrides.clear()


@pytest.fixture()
def client(db_file):
    return _signed_in(db_file)


@pytest.fixture()
def anon(db_file):
    return TestClient(app)


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_overview(client):
    response = client.get("/api/overview")
    assert response.status_code == 200
    body = response.json()
    assert body["stats"]["safety_score"] == 25
    assert len(body["alerts"]) == 13


def test_overview_missing_patient(client):
    assert client.get("/api/overview?patient_id=999").status_code == 404


def test_drug_search(client):
    response = client.get("/api/drugs/search", params={"q": "brufen"})
    assert response.status_code == 200
    assert response.json()["results"][0]["salt"] == "Ibuprofen"


def test_drug_search_requires_query(client):
    assert client.get("/api/drugs/search").status_code == 422


def test_drug_stats(client):
    body = client.get("/api/drugs/stats").json()
    assert body["salts"] >= 60


def test_medicines_list(client):
    body = client.get("/api/medicines").json()
    assert len(body["medicines"]) == 5
    assert body["medicines"][0]["also_sold_as"]


def test_add_and_remove_medicine(client):
    brand = client.get("/api/drugs/search", params={"q": "Olfen"}).json()["results"][0]
    payload = {"brand_id": brand["brand_id"], "dose": "50 mg", "frequency": "When in pain", "times": []}
    created = client.post("/api/medicines", json=payload)
    assert created.status_code == 201
    body = created.json()
    assert any(a["kind"] == "duplicate" for a in body["new_alerts"])
    assert client.delete(f"/api/medicines/{body['added_id']}").status_code == 204
    assert client.delete(f"/api/medicines/{body['added_id']}").status_code == 404


def test_add_rejects_bad_time(client):
    payload = {"brand_id": 1, "dose": "1", "frequency": "Daily", "times": ["25:99"]}
    assert client.post("/api/medicines", json=payload).status_code == 422


def test_graph(client):
    body = client.get("/api/graph").json()
    assert len(body["nodes"]) == 5
    assert body["summary"]["most_connected"] == "Voltaren"
    assert client.get("/api/graph?patient_id=999").status_code == 404


def test_drug_match_fuzzy(client):
    body = client.get("/api/drugs/match", params={"q": "panadoll"}).json()
    assert body["fuzzy"] is True
    assert body["results"][0]["brand"] == "Panadol"


@pytest.fixture()
def own_client(client):
    return client


def test_labs_get_and_catalog(client):
    body = client.get("/api/labs").json()
    assert body["summary"]["flagged"] >= 4
    assert any(row["test"] == "creatinine" for row in body["results"])
    assert len(client.get("/api/labs/catalog").json()) == 22
    assert client.get("/api/labs?patient_id=999").status_code == 404


def test_labs_save_and_delete(own_client):
    saved = own_client.post("/api/labs", json={"results": [{"test": "potassium", "value": 5.9}], "taken_on": "2026-12-01"})
    assert saved.status_code == 201
    potassium = next(r for r in saved.json()["results"] if r["test"] == "potassium")
    assert potassium["status"] == "high"
    assert own_client.delete("/api/labs/potassium").status_code == 204
    assert own_client.delete("/api/labs/potassium").status_code == 404


def test_labs_save_rejects_bad_input(own_client):
    assert own_client.post("/api/labs", json={"results": []}).status_code == 422
    assert own_client.post("/api/labs", json={"results": [{"test": "nope", "value": 1}]}).status_code == 422
    assert own_client.post("/api/labs", json={"results": [{"test": "creatinine", "value": 900}]}).status_code == 422


def test_labs_parse_rejects_bad_file(client):
    response = client.post("/api/labs/parse", files={"file": ("x.png", b"not an image", "image/png")})
    assert response.status_code == 400


def test_organs_route(client):
    body = client.get("/api/organs").json()
    assert [o["key"] for o in body["organs"]] == ["kidney", "liver", "stomach"]


def test_overview_has_organs_and_reason(client):
    body = client.get("/api/overview").json()
    assert len(body["organs"]) == 3
    assert body["score"]["reason"]


def test_pill_status_route(client):
    body = client.get("/api/pills/status").json()
    assert "model_available" in body and "ocr_available" in body


def test_prescription_rejects_bad_file(client):
    response = client.post("/api/prescription/read", files={"file": ("x.png", b"junk", "image/png")})
    assert response.status_code == 400


def test_check_route(client):
    brand = client.get("/api/drugs/search", params={"q": "Brufen"}).json()["results"][0]
    body = client.get("/api/check", params={"brand_id": brand["brand_id"]}).json()
    assert body["verdict"]["level"] == "avoid"
    assert body["alerts"] and body["organs"]
    assert client.get("/api/check", params={"brand_id": 999999}).status_code == 404
    assert client.get("/api/check").status_code == 422


def test_patients_routes(own_client):
    created = own_client.post("/api/patients", json={"name": "Sara", "age": 35, "sex": "Female", "conditions": ["Asthma"], "allergies": []})
    assert created.status_code == 201
    new_id = created.json()["id"]
    assert len(own_client.get("/api/patients").json()["patients"]) == 2
    assert own_client.post("/api/patients", json={"name": "X", "age": 500, "sex": "Male"}).status_code == 422
    assert own_client.post("/api/patients", json={"name": "X", "age": 5, "sex": "Alien"}).status_code == 422
    assert own_client.delete(f"/api/patients/{new_id}").status_code == 204
    assert own_client.delete(f"/api/patients/{new_id}").status_code == 404
    assert own_client.delete("/api/patients/1").status_code == 409


def test_reminder_routes(own_client):
    body = own_client.get("/api/reminders", params={"date": "2026-12-01"}).json()
    first = body["doses"][0]
    marked = own_client.post(
        "/api/reminders/taken",
        json={"pm_id": first["pm_id"], "time": first["original_time"], "date": "2026-12-01", "taken": True},
    )
    assert marked.json()["taken"] == 1
    bad = own_client.post("/api/reminders/taken", json={"pm_id": 999, "time": "08:00", "date": "2026-12-01", "taken": True})
    assert bad.status_code == 404
    on = own_client.put("/api/reminders/settings", json={"ramadan": True, "suhoor": "05:00", "iftar": "18:00"})
    assert on.json()["settings"]["ramadan"] is True
    assert own_client.put("/api/reminders/settings", json={"ramadan": True, "suhoor": "9:00", "iftar": "18:00"}).status_code == 422
    assert own_client.get("/api/reminders", params={"patient_id": 999}).status_code == 404


def test_edit_medicine_route(own_client):
    first = own_client.get("/api/medicines").json()["medicines"][0]
    body = {"dose": "99 mg", "frequency": "Once daily", "times": ["09:00"]}
    done = own_client.put(f"/api/medicines/{first['id']}", json=body)
    assert done.status_code == 200
    edited = next(m for m in done.json()["medicines"] if m["id"] == first["id"])
    assert edited["dose"] == "99 mg" and edited["times"] == ["09:00"]
    assert own_client.put("/api/medicines/9999", json=body).status_code == 404
    assert own_client.put(f"/api/medicines/{first['id']}", json={**body, "times": ["99:99"]}).status_code == 422


def test_edit_patient_route(own_client):
    body = {"name": "Changed", "age": 70, "sex": "Male", "conditions": ["Asthma"], "allergies": []}
    done = own_client.put("/api/patients/1", json=body)
    assert done.status_code == 200
    assert done.json()["patients"][0]["name"] == "Changed"
    assert own_client.put("/api/patients/99", json=body).status_code == 404
    assert own_client.put("/api/patients/1", json={**body, "sex": "Alien"}).status_code == 422


PROTECTED = [
    "/api/overview",
    "/api/medicines",
    "/api/graph",
    "/api/labs",
    "/api/organs",
    "/api/patients",
    "/api/reminders",
    "/api/drugs/stats",
    "/api/drugs/search?q=brufen",
    "/api/check?brand_id=1",
    "/api/account",
    "/api/assistant/history",
    "/api/assistant/status",
    "/api/auth/me",
]


@pytest.mark.parametrize("path", PROTECTED)
def test_protected_routes_need_sign_in(anon, path):
    assert anon.get(path).status_code == 401


def test_health_stays_public(anon):
    assert anon.get("/api/health").status_code == 200


def test_register_signs_in_and_creates_own_blank_profile(anon):
    reply = anon.post(
        "/api/auth/register",
        json={"name": "New Person", "username": "newbie", "password": PASSWORD, "age": 35, "sex": "Female"},
    )
    assert reply.status_code == 201
    assert reply.json()["user"]["role"] == "user"
    assert "password" not in reply.text.lower()
    assert anon.get("/api/auth/me").json()["user"]["username"] == "newbie"
    patients = anon.get("/api/patients").json()["patients"]
    assert len(patients) == 1 and patients[0]["medicine_count"] == 0 and patients[0]["age"] == 35
    assert anon.get("/api/overview").status_code == 200


def test_register_without_age_still_gets_a_profile_so_pages_work(anon):
    anon.post("/api/auth/register", json={"name": "Plain", "username": "plain", "password": PASSWORD})
    patients = anon.get("/api/patients").json()["patients"]
    assert len(patients) == 1 and patients[0]["medicine_count"] == 0
    assert anon.get("/api/overview").status_code == 200


def test_demo_account_signs_in_with_one_click_and_is_protected(db_file):
    from app.services.demo import ensure_demo_account

    conn = connect(db_file)
    try:
        ensure_demo_account(conn)
    finally:
        conn.close()
    web = TestClient(app)
    assert web.get("/api/auth/config").json()["demo"] is True
    reply = web.post("/api/auth/demo")
    assert reply.status_code == 200 and reply.json()["user"]["is_demo"] is True
    patients = web.get("/api/patients").json()["patients"]
    assert len(patients) == 1 and patients[0]["medicine_count"] > 0
    change = web.post("/api/account/password", json={"current_password": "x" * 12, "new_password": "Another-Long-Pass-1"})
    assert change.status_code in (400, 422)


def test_register_rejects_weak_and_duplicate(anon):
    weak = anon.post("/api/auth/register", json={"name": "A", "username": "weakling", "password": "short"})
    assert weak.status_code == 422
    common = anon.post("/api/auth/register", json={"name": "A", "username": "weakling", "password": "password123"})
    assert common.status_code == 422
    anon.post("/api/auth/register", json={"name": "A", "username": "taken", "password": PASSWORD})
    again = TestClient(app).post("/api/auth/register", json={"name": "B", "username": "Taken", "password": PASSWORD})
    assert again.status_code == 422


def test_session_cookie_is_http_only(db_file):
    web = TestClient(app)
    web.post("/api/auth/register", json={"name": "A", "username": "cookie", "password": PASSWORD})
    reply = TestClient(app).post("/api/auth/login", json={"username": "cookie", "password": PASSWORD})
    header = reply.headers["set-cookie"].lower()
    assert "httponly" in header and "samesite=lax" in header


def test_login_wrong_password_and_lockout(db_file):
    from app.services import auth

    conn = connect(db_file)
    auth.create_user(conn, "locky", "Locky", PASSWORD)
    conn.close()
    web = TestClient(app)
    for _ in range(4):
        assert web.post("/api/auth/login", json={"username": "locky", "password": "bad password here"}).status_code == 401
    assert web.post("/api/auth/login", json={"username": "locky", "password": "bad password here"}).status_code == 423
    assert web.post("/api/auth/login", json={"username": "locky", "password": PASSWORD}).status_code == 423


def test_login_rate_limit(db_file):
    web = TestClient(app)
    codes = [web.post("/api/auth/login", json={"username": "ghost", "password": "bad password here"}).status_code for _ in range(25)]
    assert 429 in codes


def test_logout_stops_the_old_cookie_working(client, db_file):
    saved = client.cookies.get("medilens_session")
    assert saved
    assert client.post("/api/auth/logout").status_code == 204
    assert client.get("/api/auth/me").status_code == 401
    replay = TestClient(app, cookies={"medilens_session": saved})
    assert replay.get("/api/auth/me").status_code == 401


def test_users_cannot_read_each_others_records(db_file):
    first = _signed_in(db_file, "alice", own_demo=True)
    second = _signed_in(db_file, "bobby", own_demo=False)
    brand = first.get("/api/drugs/search", params={"q": "Olfen"}).json()["results"][0]
    for path in (
        "/api/overview?patient_id=1",
        "/api/medicines?patient_id=1",
        "/api/graph?patient_id=1",
        "/api/labs?patient_id=1",
        "/api/organs?patient_id=1",
        "/api/reminders?patient_id=1",
        f"/api/check?brand_id={brand['brand_id']}&patient_id=1",
    ):
        assert first.get(path).status_code == 200, path
        assert second.get(path).status_code == 404, path
    payload = {"brand_id": brand["brand_id"], "dose": "1", "frequency": "Daily", "times": []}
    assert second.post("/api/medicines?patient_id=1", json=payload).status_code == 404
    assert second.put("/api/medicines/1?patient_id=1", json={"dose": "1", "frequency": "Daily", "times": []}).status_code == 404
    assert second.delete("/api/medicines/1?patient_id=1").status_code == 404
    assert second.post("/api/labs?patient_id=1", json={"results": [{"test": "potassium", "value": 5.0}]}).status_code == 404
    assert second.put("/api/patients/1", json={"name": "Hack", "age": 1, "sex": "Male"}).status_code == 404
    assert second.delete("/api/patients/1").status_code == 404
    assert second.put("/api/reminders/settings?patient_id=1", json={"ramadan": True}).status_code == 404
    assert 1 not in [patient["id"] for patient in second.get("/api/patients").json()["patients"]]
    assert len(first.get("/api/patients").json()["patients"]) == 1


def test_assistant_ask_for_someone_elses_profile_is_refused(db_file):
    first = _signed_in(db_file, "alice")
    second = _signed_in(db_file, "bobby", own_demo=False)
    assert first.post("/api/assistant/ask", json={"question": "milk and antibiotic", "patient_id": 1}).status_code == 200
    assert second.post("/api/assistant/ask", json={"question": "milk and antibiotic", "patient_id": 1}).status_code == 404


def test_activity_is_recorded_and_shown_in_my_account(client):
    brand = client.get("/api/drugs/search", params={"q": "Olfen"}).json()["results"][0]
    payload = {"brand_id": brand["brand_id"], "dose": "50 mg", "frequency": "When in pain", "times": []}
    added = client.post("/api/medicines", json=payload).json()["added_id"]
    client.delete(f"/api/medicines/{added}")
    client.get("/api/check", params={"brand_id": brand["brand_id"]})
    actions = [row["action"] for row in client.get("/api/account").json()["activity"]]
    assert "medicine.add" in actions and "medicine.remove" in actions and "check.run" in actions


def test_account_overview_sessions_and_profile(client):
    body = client.get("/api/account").json()
    assert body["user"]["username"] == "tester"
    assert body["sessions"][0]["current"] is True
    changed = client.put("/api/account/profile", json={"name": "Renamed"})
    assert changed.json()["user"]["name"] == "Renamed"
    off = client.put("/api/account/settings", json={"assistant_personalise": False})
    assert off.json()["user"]["assistant_personalise"] is False


def test_change_password_via_api(client, db_file):
    assert client.post("/api/account/password", json={"current_password": "wrong password", "new_password": "New-Long-Pass-1"}).status_code == 422
    assert client.post("/api/account/password", json={"current_password": PASSWORD, "new_password": "short"}).status_code == 422
    assert client.post("/api/account/password", json={"current_password": PASSWORD, "new_password": "New-Long-Pass-1"}).status_code == 204
    fresh_web = TestClient(app)
    assert fresh_web.post("/api/auth/login", json={"username": "tester", "password": PASSWORD}).status_code == 401
    assert fresh_web.post("/api/auth/login", json={"username": "tester", "password": "New-Long-Pass-1"}).status_code == 200


def test_export_my_data(client):
    reply = client.get("/api/account/export")
    assert reply.status_code == 200
    assert "attachment" in reply.headers["content-disposition"]
    data = reply.json()
    assert data["account"]["username"] == "tester"
    assert data["profiles"][0]["medicines"]
    assert "password" not in reply.text.lower()


def test_delete_my_account(client, db_file):
    assert client.post("/api/account/delete", json={"password": "wrong password"}).status_code == 422
    assert client.post("/api/account/delete", json={"password": PASSWORD}).status_code == 204
    assert client.get("/api/auth/me").status_code == 401
    assert TestClient(app).post("/api/auth/login", json={"username": "tester", "password": PASSWORD}).status_code == 401


def test_sign_out_everywhere(client, db_file):
    other = TestClient(app)
    other.post("/api/auth/login", json={"username": "tester", "password": PASSWORD})
    assert other.get("/api/auth/me").status_code == 200
    assert client.post("/api/account/sessions/end-all").status_code == 204
    assert other.get("/api/auth/me").status_code == 401
    assert client.get("/api/auth/me").status_code == 401


def test_admin_routes_need_the_admin_role(client, anon):
    for path in ("/api/admin/dashboard", "/api/admin/users", "/api/admin/activity", "/api/admin/security", "/api/admin/system"):
        assert client.get(path).status_code == 403, path
        assert anon.get(path).status_code == 401, path
    assert client.post("/api/admin/users/1/reset-code").status_code == 403


@pytest.fixture()
def boss(db_file):
    return _signed_in(db_file, "boss", role="admin", own_demo=False)


def test_admin_dashboard_users_and_detail(boss, db_file):
    from app.services import auth

    conn = connect(db_file)
    victim = auth.create_user(conn, "victim", "Victim", PASSWORD)
    from app.services.sample import copy_sample_patient

    copy_sample_patient(conn, victim)
    conn.close()
    users = boss.get("/api/admin/users").json()["users"]
    assert {u["username"] for u in users} == {"boss", "victim"}
    assert "password" not in boss.get("/api/admin/users").text.lower()
    assert boss.get("/api/admin/dashboard").json()["users"] == 2
    detail = boss.get(f"/api/admin/users/{victim}")
    assert detail.status_code == 200
    assert detail.json()["profiles"][0]["medicines"]
    assert "password" not in detail.text.lower()
    assert boss.get("/api/admin/users/9999").status_code == 404
    victim_web = TestClient(app)
    victim_web.post("/api/auth/login", json={"username": "victim", "password": PASSWORD})
    views = victim_web.get("/api/account").json()["admin_views"]
    assert views and views[0]["admin"] == "boss"


def test_admin_actions_and_guards(boss, db_file):
    from app.services import auth

    conn = connect(db_file)
    victim = auth.create_user(conn, "victim", "Victim", PASSWORD)
    conn.close()
    me = boss.get("/api/auth/me").json()["user"]["id"]
    assert boss.post(f"/api/admin/users/{me}/disable").status_code == 422
    assert boss.post(f"/api/admin/users/{me}/role", json={"role": "user"}).status_code == 422
    assert boss.delete(f"/api/admin/users/{me}").status_code == 422
    assert boss.post(f"/api/admin/users/{victim}/disable").status_code == 200
    assert TestClient(app).post("/api/auth/login", json={"username": "victim", "password": PASSWORD}).status_code == 403
    assert boss.post(f"/api/admin/users/{victim}/enable").status_code == 200
    code = boss.post(f"/api/admin/users/{victim}/reset-code").json()["code"]
    web = TestClient(app)
    assert web.post("/api/auth/reset", json={"username": "victim", "code": code, "new_password": "Brand-New-Pass-1"}).status_code == 204
    assert web.post("/api/auth/login", json={"username": "victim", "password": "Brand-New-Pass-1"}).status_code == 200
    assert web.post("/api/auth/reset", json={"username": "victim", "code": code, "new_password": "Another-New-Pass-1"}).status_code == 400
    assert boss.delete(f"/api/admin/users/{victim}").status_code == 200


def test_admin_create_user_and_logs(boss):
    made = boss.post("/api/admin/users", json={"username": "clerk", "name": "Clerk", "password": PASSWORD, "role": "user"})
    assert made.status_code == 201
    assert boss.post("/api/admin/users", json={"username": "clerk", "name": "Clerk", "password": PASSWORD, "role": "user"}).status_code == 422
    activity = boss.get("/api/admin/activity", params={"action": "create_user"}).json()["rows"]
    assert activity and activity[0]["username"] == "boss"
    csv_reply = boss.get("/api/admin/activity.csv")
    assert csv_reply.status_code == 200 and csv_reply.text.startswith("time,user_id")
    assert boss.get("/api/admin/logins").json()["rows"]
    assert any(e["kind"] == "user_created" for e in boss.get("/api/admin/security").json()["rows"])


def test_admin_drug_data_and_knowledge(boss):
    drugs = boss.get("/api/admin/drugs").json()
    assert drugs["summary"]["verified"] == 0 and drugs["salts"]
    first = drugs["interactions"][0]["id"]
    assert boss.post(f"/api/admin/drugs/interactions/{first}/verify", json={"verified": True, "source": ""}).status_code == 422
    done = boss.post(f"/api/admin/drugs/interactions/{first}/verify", json={"verified": True, "source": "Public page"})
    assert done.json()["summary"]["verified"] == 1
    doc = {"title": "Test note", "topic": "general", "source": "Clinic", "licence": "Own", "body": "A clinic note about hydration that is long enough to count."}
    added = boss.post("/api/admin/knowledge", json=doc)
    assert added.status_code == 201
    assert boss.post("/api/admin/knowledge", json={**doc, "topic": "bogus"}).status_code == 422
    doc_id = added.json()["id"]
    assert boss.put(f"/api/admin/knowledge/{doc_id}", json={**doc, "enabled": False}).status_code == 200
    assert boss.post("/api/admin/knowledge/rebuild").json()["passages"] > 20
    assert boss.delete(f"/api/admin/knowledge/{doc_id}").status_code == 200
    assert boss.delete(f"/api/admin/knowledge/{doc_id}").status_code == 404


def test_admin_system_health(boss):
    body = boss.get("/api/admin/system").json()
    assert "model" in body and body["database_bytes"] > 0 and body["knowledge_passages"] > 20


def test_assistant_routes(client):
    answer = client.post("/api/assistant/ask", json={"question": "Can I drink milk with this antibiotic?"})
    assert answer.status_code == 200
    body = answer.json()
    assert body["sources"][0]["title"] == "Milk, dairy and some antibiotics"
    emergency = client.post("/api/assistant/ask", json={"question": "I have chest pain"}).json()
    assert emergency["emergency"]["numbers"][0]["number"] == "1122"
    refused = client.post("/api/assistant/ask", json={"question": "how many mg of brufen should I take"}).json()
    assert refused["refused"] == "dose"
    assert len(client.get("/api/assistant/history").json()["messages"]) == 3
    assert client.post("/api/assistant/ask", json={"question": ""}).status_code == 422
    assert client.post("/api/assistant/ask", json={"question": "hi", "language": "xx"}).status_code == 422
    assert client.get("/api/assistant/status").json()["documents"] >= 25
    assert client.delete("/api/assistant/history").status_code == 204
    assert client.get("/api/assistant/history").json()["messages"] == []


def test_username_available_endpoint(anon):
    anon.post("/api/auth/register", json={"name": "A", "username": "Taken2", "password": PASSWORD})
    free = TestClient(app).get("/api/auth/username-available", params={"name": "fresh-name"}).json()
    assert free["available"] is True
    used = TestClient(app).get("/api/auth/username-available", params={"name": "taken2"}).json()
    assert used["available"] is False and "exists" in used["message"]
    short = TestClient(app).get("/api/auth/username-available", params={"name": "ab"}).json()
    assert short["available"] is False
