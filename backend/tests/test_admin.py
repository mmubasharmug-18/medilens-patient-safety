import sqlite3

import pytest

from app.services import admin, auth, retrieval


def make(conn, username, role="user", sample=True):
    user_id = auth.create_user(conn, username, username.title(), "Correct-Horse-Battery-1", role)
    if sample:
        from app.services.sample import copy_sample_patient

        copy_sample_patient(conn, user_id)
    return auth.get_user(conn, user_id)


@pytest.fixture()
def world(fresh):
    boss = make(fresh, "boss", "admin", sample=False)
    ann = make(fresh, "ann")
    bob = make(fresh, "bob")
    return fresh, boss, ann, bob


def test_dashboard_counts(world):
    conn, boss, ann, bob = world
    auth.login(conn, "ann", "Correct-Horse-Battery-1")
    with pytest.raises(auth.AuthError):
        auth.login(conn, "bob", "wrong password here")
    data = admin.dashboard(conn)
    assert data["users"] == 3 and data["admins"] == 1
    assert data["signed_in_now"] == 1
    assert data["logins_today"] == 1 and data["failed_logins_today"] == 1
    assert data["alerts_raised"] > 0 and data["medicines"] > 0


def test_user_list_search_and_status_filter(world):
    conn, boss, ann, bob = world
    for _ in range(5):
        with pytest.raises(auth.AuthError):
            auth.login(conn, "bob", "wrong password here")
    assert len(admin.list_users(conn)) == 3
    assert [u["username"] for u in admin.list_users(conn, "an")] == ["ann"]
    assert [u["username"] for u in admin.list_users(conn, status="locked")] == ["bob"]
    admin.unlock(conn, boss, bob["id"])
    assert admin.list_users(conn, status="locked") == []


def test_user_detail_is_logged_and_shown_to_the_user(world):
    conn, boss, ann, bob = world
    detail = admin.user_detail(conn, ann["id"], boss)
    assert detail["profiles"] and detail["profiles"][0]["medicines"]
    assert "password" not in str(detail).lower()
    views = auth.admin_views_for(conn, ann["id"])
    assert views and views[0]["admin"] == "boss"
    assert auth.admin_views_for(conn, bob["id"]) == []


def test_disable_blocks_login_and_ends_sessions(world):
    conn, boss, ann, bob = world
    _, token = auth.login(conn, "ann", "Correct-Horse-Battery-1")
    admin.set_status(conn, boss, ann["id"], True)
    assert auth.user_for_token(conn, token) is None
    assert [u["status"] for u in admin.list_users(conn, "ann")] == ["disabled"]
    admin.set_status(conn, boss, ann["id"], False)
    auth.login(conn, "ann", "Correct-Horse-Battery-1")


def test_admin_cannot_change_or_remove_self(world):
    conn, boss, ann, bob = world
    with pytest.raises(ValueError):
        admin.set_status(conn, boss, boss["id"], True)
    with pytest.raises(ValueError):
        admin.set_role(conn, boss, boss["id"], "user")
    with pytest.raises(ValueError):
        admin.delete_user(conn, boss, boss["id"])


def test_last_admin_cannot_be_removed(world):
    conn, boss, ann, bob = world
    admin.set_role(conn, boss, ann["id"], "admin")
    ann_row = auth.get_user(conn, ann["id"])
    admin.set_role(conn, ann_row, boss["id"], "user")
    with pytest.raises(ValueError):
        admin.set_role(conn, auth.get_user(conn, boss["id"]), ann["id"], "user")
    with pytest.raises(ValueError):
        admin.delete_user(conn, auth.get_user(conn, boss["id"]), ann["id"])
    with pytest.raises(ValueError):
        admin.set_status(conn, auth.get_user(conn, boss["id"]), ann["id"], True)


def test_delete_user_removes_data_and_is_logged(world):
    conn, boss, ann, bob = world
    admin.delete_user(conn, boss, ann["id"])
    assert conn.execute("SELECT COUNT(*) FROM patients WHERE user_id = ?", (ann["id"],)).fetchone()[0] == 0
    kinds = [e["kind"] for e in admin.security_events(conn)]
    assert "user_deleted" in kinds


def test_reset_code_is_logged_and_works(world):
    conn, boss, ann, bob = world
    code = admin.issue_code(conn, boss, ann["id"])
    assert any(e["kind"] == "reset_code_issued" for e in admin.security_events(conn))
    auth.reset_with_code(conn, "ann", code, "Brand-New-Pass-1")


def test_create_user_by_admin(world):
    conn, boss, ann, bob = world
    new_id = admin.create_user(conn, boss, "clinic", "Clinic Desk", "Fine-Long-Pass-1", "user")
    assert auth.get_user(conn, new_id)["role"] == "user"
    with pytest.raises(ValueError):
        admin.create_user(conn, boss, "clinic", "Again", "Fine-Long-Pass-1", "user")


def test_activity_filters_and_csv(world):
    conn, boss, ann, bob = world
    auth.log_action(conn, ann, "medicine.add", "=HYPERLINK(1)")
    auth.log_action(conn, bob, "check.run", "Panadol")
    assert len(admin.activity(conn)) >= 2
    assert [r["username"] for r in admin.activity(conn, user_id=bob["id"])] == ["bob"]
    assert [r["action"] for r in admin.activity(conn, action="medicine")] == ["medicine.add"]
    assert admin.activity(conn, date_from="2999-01-01") == []
    text = admin.activity_csv(conn)
    assert text.splitlines()[0] == "time,user_id,username,action,target,result"
    assert "'=HYPERLINK(1)" in text


def test_sessions_list_and_end(world):
    conn, boss, ann, bob = world
    auth.login(conn, "ann", "Correct-Horse-Battery-1")
    sessions = admin.active_sessions(conn)
    assert len(sessions) == 1
    admin.end_session(conn, boss, sessions[0]["handle"])
    assert admin.active_sessions(conn) == []
    with pytest.raises(LookupError):
        admin.end_session(conn, boss, 999)


def test_interaction_edit_and_verify(world):
    conn, boss, ann, bob = world
    first = admin.list_interactions(conn)[0]
    assert first["verified"] is False
    with pytest.raises(ValueError):
        admin.verify_interaction(conn, boss, first["id"], True, "")
    admin.verify_interaction(conn, boss, first["id"], True, "Public drug interaction page")
    assert admin.verification_summary(conn)["verified"] == 1
    admin.update_interaction(conn, boss, first["id"], "major", "New effect", "New advice", "kidney")
    assert admin.verification_summary(conn)["verified"] == 0
    with pytest.raises(ValueError):
        admin.update_interaction(conn, boss, first["id"], "huge", "x", "y", "")
    with pytest.raises(LookupError):
        admin.update_interaction(conn, boss, 99999, "major", "x", "y", "")


def test_add_interaction_rules(world):
    conn, boss, ann, bob = world
    salts = admin.list_salts(conn)
    free = conn.execute(
        "SELECT a.id AS a, b.id AS b FROM salts a JOIN salts b ON a.id < b.id "
        "WHERE NOT EXISTS (SELECT 1 FROM interactions i WHERE i.salt_a_id = a.id AND i.salt_b_id = b.id) LIMIT 1"
    ).fetchone()
    new_id = admin.add_interaction(conn, boss, free["b"], free["a"], "minor", "Mild effect", "Be careful", "")
    assert new_id
    with pytest.raises(ValueError):
        admin.add_interaction(conn, boss, free["a"], free["b"], "minor", "Mild effect", "Be careful", "")
    with pytest.raises(ValueError):
        admin.add_interaction(conn, boss, salts[0]["id"], salts[0]["id"], "minor", "x", "y", "")


def test_add_brand(world):
    conn, boss, ann, bob = world
    salt = admin.list_salts(conn)[0]
    brand_id = admin.add_brand(conn, boss, "Testbrand", salt["id"], "10 mg", "Tablet")
    assert brand_id
    with pytest.raises(ValueError):
        admin.add_brand(conn, boss, "Testbrand", salt["id"], "10 mg", "Tablet")
    with pytest.raises(LookupError):
        admin.add_brand(conn, boss, "Other", 99999, "10 mg", "Tablet")


def test_knowledge_documents_change_what_the_assistant_finds(world):
    conn, boss, ann, bob = world
    assert retrieval.search(conn, "zorblax quuxify remedy") == []
    admin.add_knowledge(
        conn, boss, "Zorblax care", "general", "Clinic leaflet", "Own text",
        "Zorblax quuxify remedy: rest, drink water, and see a doctor if it continues for three days.",
    )
    found = retrieval.search(conn, "zorblax quuxify remedy")
    assert found and found[0]["title"] == "Zorblax care"
    doc_id = found[0]["doc_id"]
    docs = admin.list_knowledge(conn)
    doc = next(d for d in docs if d["id"] == doc_id)
    admin.update_knowledge(conn, boss, doc_id, doc["title"], doc["topic"], doc["source"], doc["licence"], doc["body"], False)
    assert retrieval.search(conn, "zorblax quuxify remedy") == []
    admin.delete_knowledge(conn, boss, doc_id)
    with pytest.raises(LookupError):
        admin.delete_knowledge(conn, boss, doc_id)


def test_knowledge_validation(world):
    conn, boss, ann, bob = world
    with pytest.raises(ValueError):
        admin.add_knowledge(conn, boss, "T", "bogus", "s", "l", "x" * 60)
    with pytest.raises(ValueError):
        admin.add_knowledge(conn, boss, "T", "diet", "", "l", "x" * 60)
    with pytest.raises(ValueError):
        admin.add_knowledge(conn, boss, "T", "diet", "s", "l", "short")


def test_rebuild_index(world):
    conn, boss, ann, bob = world
    assert admin.rebuild_index(conn, boss)["passages"] > 20


def test_backup_and_restore(tmp_path, monkeypatch, world):
    conn, boss, ann, bob = world
    monkeypatch.setattr(admin, "BACKUP_DIR", tmp_path / "backups")
    name = admin.backup(conn, boss)
    assert admin.list_backups()[0]["name"] == name
    conn.execute("DELETE FROM users WHERE username = 'bob'")
    conn.commit()
    assert len(admin.list_users(conn)) == 2
    admin.restore(conn, boss, name)
    assert len(admin.list_users(conn)) == 3
    with pytest.raises(LookupError):
        admin.restore(conn, boss, "../etc/passwd")
    with pytest.raises(LookupError):
        admin.restore(conn, boss, "medilens-missing.db")


def test_restore_rejects_other_versions(tmp_path, monkeypatch, world):
    conn, boss, ann, bob = world
    monkeypatch.setattr(admin, "BACKUP_DIR", tmp_path)
    old = sqlite3.connect(str(tmp_path / "medilens-old.db"))
    old.execute("CREATE TABLE x (a)")
    old.execute("PRAGMA user_version = 1")
    old.commit()
    old.close()
    with pytest.raises(ValueError):
        admin.restore(conn, boss, "medilens-old.db")
