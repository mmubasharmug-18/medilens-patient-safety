import pytest

from app.services import auth, security
from app.services.family import list_patients


def make_user(conn, username="mobi", password="Correct-Horse-Battery-1", role="user", sample=True):
    user_id = auth.create_user(conn, username, "Test User", password, role)
    if sample:
        from app.services.sample import copy_sample_patient

        copy_sample_patient(conn, user_id)
    return user_id


def test_password_policy(fresh):
    for bad in ("short", "password123", "aaaaaaaaaaaa", "nocapital-1!", "NOSMALL-1!", "NoDigits-!!", "NoSpecial123", "Sh0rt!a", "Has Space-1A"):
        with pytest.raises(ValueError):
            security.check_password(bad, "mobi")
    with pytest.raises(ValueError):
        security.check_password("mobi-mobi-mobi", "mobi-mobi-mobi")
    assert security.check_password("Fine-Long-Pass-1") == "Fine-Long-Pass-1"


def test_username_taken_ignores_case(fresh):
    auth.create_user(fresh, "Mobi", "Mobi", "Fine-Long-Pass-1")
    assert auth.username_taken(fresh, "mobi")
    assert not auth.username_taken(fresh, "someone-else")
    with pytest.raises(ValueError, match="already exists"):
        auth.create_user(fresh, "MOBI", "Other", "Fine-Long-Pass-1")


def test_username_rules():
    with pytest.raises(ValueError):
        security.check_username("ab")
    with pytest.raises(ValueError):
        security.check_username("two words")
    assert security.check_username("  mobi  ") == "mobi"


def test_password_is_hashed_and_verifies(fresh):
    user_id = make_user(fresh)
    row = auth.get_user(fresh, user_id)
    assert "Correct-Horse-1" not in row["password_hash"]
    assert security.verify_password("Correct-Horse-Battery-1", row["password_hash"])
    assert not security.verify_password("wrong password here", row["password_hash"])


def test_duplicate_username_is_refused_in_any_case(fresh):
    make_user(fresh, "Mobi")
    with pytest.raises(ValueError):
        make_user(fresh, "mobi")


def test_new_user_gets_own_blank_profile_not_demo_data(fresh):
    first = auth.create_user(fresh, "one", "One", "Correct-Horse-Battery-1", "user", 40, "Male")
    second = auth.create_user(fresh, "two", "Two", "Correct-Horse-Battery-1", "user", 40, "Male")
    mine = list_patients(fresh, first)
    theirs = list_patients(fresh, second)
    assert len(mine) == 1 and len(theirs) == 1
    assert mine[0]["id"] != theirs[0]["id"]
    assert mine[0]["medicine_count"] == 0
    assert mine[0]["age"] == 40
    assert all(p["id"] != 1 for p in mine + theirs)


def test_user_without_age_and_sex_has_no_profile_yet(fresh):
    user_id = make_user(fresh, "empty", sample=False)
    assert list_patients(fresh, user_id) == []


def test_login_success_and_token_round_trip(fresh):
    make_user(fresh)
    row, token = auth.login(fresh, "mobi", "Correct-Horse-Battery-1", "Chrome on Windows")
    assert row["last_login"]
    found = auth.user_for_token(fresh, token)
    assert found["username"] == "mobi"


def test_username_login_ignores_case(fresh):
    make_user(fresh, "MoBi")
    row, _ = auth.login(fresh, "mobi", "Correct-Horse-Battery-1")
    assert row["username"] == "MoBi"


def test_wrong_password_and_unknown_user_look_the_same(fresh):
    make_user(fresh)
    with pytest.raises(auth.AuthError) as wrong:
        auth.login(fresh, "mobi", "not the password")
    with pytest.raises(auth.AuthError) as unknown:
        auth.login(fresh, "nobody", "not the password")
    assert str(wrong.value) == str(unknown.value)


def test_tampered_or_empty_token_is_rejected(fresh):
    make_user(fresh)
    _, token = auth.login(fresh, "mobi", "Correct-Horse-Battery-1")
    assert auth.user_for_token(fresh, token + "x") is None
    assert auth.user_for_token(fresh, "abc.def") is None
    assert auth.user_for_token(fresh, "") is None
    assert auth.user_for_token(fresh, None) is None


def test_logout_kills_the_session(fresh):
    make_user(fresh)
    _, token = auth.login(fresh, "mobi", "Correct-Horse-Battery-1")
    row = auth.user_for_token(fresh, token)
    auth.logout(fresh, row)
    assert auth.user_for_token(fresh, token) is None


def test_expired_session_is_rejected(fresh):
    make_user(fresh)
    _, token = auth.login(fresh, "mobi", "Correct-Horse-Battery-1")
    fresh.execute("UPDATE sessions SET expires_at = '2000-01-01T00:00:00Z'")
    fresh.commit()
    assert auth.user_for_token(fresh, token) is None


def test_lockout_after_five_wrong_passwords(fresh):
    make_user(fresh)
    for _ in range(4):
        with pytest.raises(auth.AuthError):
            auth.login(fresh, "mobi", "bad password here")
    with pytest.raises(auth.LockedError):
        auth.login(fresh, "mobi", "bad password here")
    with pytest.raises(auth.LockedError):
        auth.login(fresh, "mobi", "Correct-Horse-Battery-1")
    kinds = [r["kind"] for r in fresh.execute("SELECT kind FROM security_events").fetchall()]
    assert kinds.count("failed_login") == 5
    assert "account_locked" in kinds


def test_success_resets_failed_counter(fresh):
    make_user(fresh)
    for _ in range(3):
        with pytest.raises(auth.AuthError):
            auth.login(fresh, "mobi", "bad password here")
    auth.login(fresh, "mobi", "Correct-Horse-Battery-1")
    for _ in range(4):
        with pytest.raises(auth.AuthError):
            auth.login(fresh, "mobi", "bad password here")
    auth.login(fresh, "mobi", "Correct-Horse-Battery-1")


def test_disabled_user_cannot_login_or_use_old_token(fresh):
    user_id = make_user(fresh)
    _, token = auth.login(fresh, "mobi", "Correct-Horse-Battery-1")
    fresh.execute("UPDATE users SET status = 'disabled' WHERE id = ?", (user_id,))
    fresh.commit()
    assert auth.user_for_token(fresh, token) is None
    with pytest.raises(auth.DisabledError):
        auth.login(fresh, "mobi", "Correct-Horse-Battery-1")


def test_login_history_records_events(fresh):
    make_user(fresh)
    with pytest.raises(auth.AuthError):
        auth.login(fresh, "mobi", "bad password here")
    _, token = auth.login(fresh, "mobi", "Correct-Horse-Battery-1")
    auth.logout(fresh, auth.user_for_token(fresh, token))
    events = [r["event"] for r in fresh.execute("SELECT event FROM login_history ORDER BY id").fetchall()]
    assert events == ["failed", "login", "logout"]


def test_change_password_ends_other_sessions_only(fresh):
    make_user(fresh)
    _, first = auth.login(fresh, "mobi", "Correct-Horse-Battery-1")
    _, second = auth.login(fresh, "mobi", "Correct-Horse-Battery-1")
    row = auth.user_for_token(fresh, second)
    auth.change_password(fresh, row, "Correct-Horse-Battery-1", "Another-Long-Pass-1")
    assert auth.user_for_token(fresh, first) is None
    assert auth.user_for_token(fresh, second) is not None
    auth.login(fresh, "mobi", "Another-Long-Pass-1")


def test_change_password_needs_current_and_policy(fresh):
    make_user(fresh)
    _, token = auth.login(fresh, "mobi", "Correct-Horse-Battery-1")
    row = auth.user_for_token(fresh, token)
    with pytest.raises(ValueError):
        auth.change_password(fresh, row, "wrong current", "Another-Long-Pass-1")
    with pytest.raises(ValueError):
        auth.change_password(fresh, row, "Correct-Horse-Battery-1", "short")


def test_reset_code_flow(fresh):
    user_id = make_user(fresh)
    admin_id = make_user(fresh, "boss", role="admin", sample=False)
    admin_row = auth.get_user(fresh, admin_id)
    _, token = auth.login(fresh, "mobi", "Correct-Horse-Battery-1")
    code = auth.issue_reset_code(fresh, user_id, admin_row)
    assert len(code) == 8
    with pytest.raises(auth.AuthError):
        auth.reset_with_code(fresh, "mobi", "WRONGCODE", "Brand-New-Pass-1")
    auth.reset_with_code(fresh, "mobi", code, "Brand-New-Pass-1")
    assert auth.user_for_token(fresh, token) is None
    auth.login(fresh, "mobi", "Brand-New-Pass-1")
    with pytest.raises(auth.AuthError):
        auth.reset_with_code(fresh, "mobi", code, "yet another password")


def test_expired_reset_code_is_refused(fresh):
    user_id = make_user(fresh)
    admin_row = auth.get_user(fresh, make_user(fresh, "boss", role="admin", sample=False))
    code = auth.issue_reset_code(fresh, user_id, admin_row)
    fresh.execute("UPDATE users SET reset_expires = '2000-01-01T00:00:00Z' WHERE id = ?", (user_id,))
    fresh.commit()
    with pytest.raises(auth.AuthError):
        auth.reset_with_code(fresh, "mobi", code, "Brand-New-Pass-1")


def test_delete_account_removes_all_data(fresh):
    user_id = make_user(fresh)
    _, token = auth.login(fresh, "mobi", "Correct-Horse-Battery-1")
    row = auth.user_for_token(fresh, token)
    with pytest.raises(ValueError):
        auth.delete_account(fresh, row, "wrong password here")
    auth.delete_account(fresh, row, "Correct-Horse-Battery-1")
    assert fresh.execute("SELECT COUNT(*) FROM users WHERE id = ?", (user_id,)).fetchone()[0] == 0
    assert fresh.execute("SELECT COUNT(*) FROM patients WHERE user_id = ?", (user_id,)).fetchone()[0] == 0
    assert fresh.execute("SELECT COUNT(*) FROM sessions").fetchone()[0] == 0


def test_only_admin_cannot_delete_own_account(fresh):
    make_user(fresh, "boss", role="admin", sample=False)
    _, token = auth.login(fresh, "boss", "Correct-Horse-Battery-1")
    row = auth.user_for_token(fresh, token)
    with pytest.raises(ValueError):
        auth.delete_account(fresh, row, "Correct-Horse-Battery-1")


def test_actions_are_logged_per_user(fresh):
    user_id = make_user(fresh)
    other_id = make_user(fresh, "other")
    row = auth.get_user(fresh, user_id)
    auth.log_action(fresh, row, "medicine.add", "Brufen")
    assert [a["action"] for a in auth.activity_for(fresh, user_id)] == ["medicine.add"]
    assert auth.activity_for(fresh, other_id) == []


def test_rate_limiter_blocks_then_recovers():
    clock = {"now": 0.0}
    limiter = security.RateLimiter(limit=3, window_seconds=60, clock=lambda: clock["now"])
    assert all(limiter.allow("ip") for _ in range(3))
    assert not limiter.allow("ip")
    assert limiter.allow("other")
    clock["now"] = 61
    assert limiter.allow("ip")


def test_device_description():
    text = auth.describe_device("Mozilla/5.0 (Windows NT 10.0) Chrome/120 Safari/537", "1.2.3.4")
    assert text == "Chrome on Windows (1.2.3.4)"
    assert auth.describe_device("", "") == "Browser on unknown system"


def test_export_contains_own_data_only(fresh):
    from app.services import account, assistant

    mine = make_user(fresh)
    make_user(fresh, "zzstranger")
    row = auth.get_user(fresh, mine)
    assistant.ask(fresh, row, "Can I drink milk with this antibiotic?")
    data = account.export_user_data(fresh, row)
    assert data["account"]["username"] == "mobi"
    assert len(data["profiles"]) == 1 and data["profiles"][0]["medicines"]
    assert data["profiles"][0]["labs"]
    assert len(data["assistant_history"]) == 1
    text = account.export_json(fresh, row)
    assert "password" not in text.lower() and "zzstranger" not in text


def test_create_admin_command(tmp_path, monkeypatch):
    import sys

    from app import create_admin, db, seed
    from app.db import connect

    target = tmp_path / "cli.db"
    monkeypatch.setattr(db, "DB_PATH", target)
    monkeypatch.setattr(seed, "DB_PATH", target)
    monkeypatch.setattr(sys, "argv", ["create_admin", "--username", "root", "--name", "Root", "--password", "Long-Secret-Phrase-1"])
    create_admin.main()
    conn = connect(target)
    row = conn.execute("SELECT role FROM users WHERE username = 'root'").fetchone()
    assert row["role"] == "admin"
    assert conn.execute("SELECT COUNT(*) FROM patients WHERE user_id IS NOT NULL").fetchone()[0] == 0
    conn.close()
    monkeypatch.setattr(sys, "argv", ["create_admin", "--username", "root", "--name", "Root", "--password", "Long-Secret-Phrase-1"])
    with pytest.raises(SystemExit):
        create_admin.main()


def test_ensure_profile_gives_blank_user_a_profile(fresh):
    from app.services.sample import ensure_profile

    user_id = auth.create_user(fresh, "noprofile", "No Profile", "Correct-Horse-Battery-1")
    user = auth.get_user(fresh, user_id)
    assert fresh.execute("SELECT COUNT(*) FROM patients WHERE user_id = ?", (user_id,)).fetchone()[0] == 0
    ensure_profile(fresh, user)
    ensure_profile(fresh, user)
    assert fresh.execute("SELECT COUNT(*) FROM patients WHERE user_id = ?", (user_id,)).fetchone()[0] == 1


def test_demo_account_is_the_only_one_with_demo_data(fresh):
    from app.services.demo import ensure_demo_account

    other = auth.create_user(fresh, "someone", "Someone", "Correct-Horse-Battery-1", "user", 40, "Male")
    ensure_demo_account(fresh)
    ensure_demo_account(fresh)
    demo = fresh.execute("SELECT id FROM users WHERE username = 'demo'").fetchone()["id"]
    demo_profiles = list_patients(fresh, demo)
    assert len(demo_profiles) == 1 and demo_profiles[0]["medicine_count"] > 0
    assert all(p["medicine_count"] == 0 for p in list_patients(fresh, other))


def test_demo_account_is_protected(fresh):
    from app.config import DEMO_PASSWORD
    from app.services.demo import ensure_demo_account

    ensure_demo_account(fresh)
    boss = auth.get_user(fresh, make_user(fresh, "boss", role="admin"))
    row, _ = auth.login(fresh, "demo", DEMO_PASSWORD)
    assert auth.public_user(row)["is_demo"] is True
    with pytest.raises(ValueError):
        auth.change_password(fresh, row, DEMO_PASSWORD, "Another-Long-Pass-1")
    with pytest.raises(ValueError):
        auth.delete_account(fresh, row, DEMO_PASSWORD)
    with pytest.raises(ValueError):
        auth.issue_reset_code(fresh, row["id"], boss)
    for _ in range(8):
        with pytest.raises(auth.AuthError):
            auth.login(fresh, "demo", "wrong password here")
    auth.login(fresh, "demo", DEMO_PASSWORD)


def test_terminal_password_reset_unlocks_and_signs_out(fresh):
    make_user(fresh, "boss", role="admin")
    _, token = auth.login(fresh, "boss", "Correct-Horse-Battery-1")
    for _ in range(6):
        with pytest.raises(auth.AuthError):
            auth.login(fresh, "boss", "wrong password here")
    assert auth.set_password_from_terminal(fresh, "BOSS", "Brand-New-Pass-1") == "boss"
    assert auth.user_for_token(fresh, token) is None
    row, _ = auth.login(fresh, "boss", "Brand-New-Pass-1")
    assert row["role"] == "admin"
    with pytest.raises(LookupError):
        auth.set_password_from_terminal(fresh, "nobody", "Brand-New-Pass-1")
    with pytest.raises(ValueError):
        auth.set_password_from_terminal(fresh, "boss", "short")
