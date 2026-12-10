from datetime import datetime, timezone

from app.config import DEMO_USERNAME, LOCK_MINUTES, MAX_FAILED_LOGINS, SESSION_HOURS
from app.services import avatar, family, security

ROLES = ("user", "admin")


class AuthError(Exception):
    pass


class LockedError(AuthError):
    def __init__(self, minutes):
        super().__init__(f"Too many wrong passwords. Try again in {minutes} minute{'s' if minutes != 1 else ''}")
        self.minutes = minutes


class DisabledError(AuthError):
    pass


def describe_device(user_agent, ip=""):
    agent = user_agent or ""
    browser = "Browser"
    for needle, label in (("Edg/", "Edge"), ("OPR/", "Opera"), ("Firefox/", "Firefox"), ("Chrome/", "Chrome"), ("Safari/", "Safari")):
        if needle in agent:
            browser = label
            break
    system = "unknown system"
    for needle, label in (("Windows", "Windows"), ("Android", "Android"), ("iPhone", "iPhone"), ("iPad", "iPad"), ("Mac OS", "macOS"), ("Linux", "Linux")):
        if needle in agent:
            system = label
            break
    text = f"{browser} on {system}"
    return f"{text} ({ip})" if ip else text


def is_demo(row):
    return row is not None and row["username"].lower() == DEMO_USERNAME


def public_user(row):
    if row is None:
        return None
    return {
        "id": row["id"],
        "username": row["username"],
        "name": row["name"],
        "role": row["role"],
        "is_demo": is_demo(row),
        "assistant_personalise": bool(row["assistant_personalise"]),
        "avatar_version": avatar.version(row["id"]),
        "created_at": row["created_at"],
        "last_login": row["last_login"],
    }


def log_action(conn, user, action, target="", result="ok"):
    user_id = user["id"] if user else None
    username = user["username"] if user else ""
    conn.execute(
        "INSERT INTO audit_log (ts, user_id, username, action, target, result) VALUES (?, ?, ?, ?, ?, ?)",
        (security.stamp(), user_id, username, action, str(target)[:200], result),
    )
    conn.commit()


def log_security(conn, kind, user_id=None, actor_id=None, username="", detail=""):
    conn.execute(
        "INSERT INTO security_events (ts, kind, user_id, actor_id, username, detail) VALUES (?, ?, ?, ?, ?, ?)",
        (security.stamp(), kind, user_id, actor_id, username, str(detail)[:300]),
    )
    conn.commit()


def log_login(conn, event, user_id, username, device):
    conn.execute(
        "INSERT INTO login_history (ts, user_id, username, event, device) VALUES (?, ?, ?, ?, ?)",
        (security.stamp(), user_id, username, event, device[:160]),
    )
    conn.commit()


def username_taken(conn, username):
    row = conn.execute("SELECT 1 FROM users WHERE lower(username) = lower(?)", (username,)).fetchone()
    return row is not None


def create_user(conn, username, name, password, role="user", age=None, sex=None):
    username = security.check_username(username)
    name = " ".join(str(name).split())
    if not name or len(name) > 60:
        raise ValueError("Name is required and must be under 60 characters")
    if role not in ROLES:
        raise ValueError("Role must be user or admin")
    security.check_password(password, username)
    if username_taken(conn, username):
        raise ValueError("This username already exists. Choose another name")
    cursor = conn.execute(
        "INSERT INTO users (username, name, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
        (username, name, security.hash_password(password), role, security.stamp()),
    )
    user_id = cursor.lastrowid
    conn.commit()
    if age is not None and sex is not None:
        try:
            family.create_patient(conn, name, age, sex, [], [], user_id)
        except ValueError:
            conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            raise
    return user_id


def get_user(conn, user_id):
    return conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def _minutes_left(locked_until):
    end = datetime.strptime(locked_until, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    seconds = (end - security.utcnow()).total_seconds()
    return max(1, int(seconds // 60) + 1)


def login(conn, username, password, device=""):
    username = " ".join(str(username).split())
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if row is None:
        security.verify_password(password, security.hash_password("placeholder-password"))
        log_login(conn, "failed", None, username, device)
        log_security(conn, "failed_login", None, None, username, "unknown username")
        raise AuthError("Wrong username or password")
    if row["status"] == "disabled":
        log_login(conn, "failed", row["id"], row["username"], device)
        log_security(conn, "failed_login", row["id"], None, row["username"], "account disabled")
        raise DisabledError("This account is disabled. Ask the admin")
    if row["locked_until"] and row["locked_until"] > security.stamp():
        log_login(conn, "failed", row["id"], row["username"], device)
        raise LockedError(_minutes_left(row["locked_until"]))
    if not security.verify_password(password, row["password_hash"]):
        attempts = row["failed_attempts"] + 1
        log_login(conn, "failed", row["id"], row["username"], device)
        log_security(conn, "failed_login", row["id"], None, row["username"], f"attempt {attempts}")
        if is_demo(row):
            raise AuthError("Wrong username or password")
        if attempts >= MAX_FAILED_LOGINS:
            conn.execute(
                "UPDATE users SET failed_attempts = 0, locked_until = ? WHERE id = ?",
                (security.later(minutes=LOCK_MINUTES), row["id"]),
            )
            conn.commit()
            log_security(conn, "account_locked", row["id"], None, row["username"], f"{LOCK_MINUTES} minutes")
            raise LockedError(LOCK_MINUTES)
        conn.execute("UPDATE users SET failed_attempts = ? WHERE id = ?", (attempts, row["id"]))
        conn.commit()
        raise AuthError("Wrong username or password")
    conn.execute(
        "UPDATE users SET failed_attempts = 0, locked_until = NULL, last_login = ? WHERE id = ?",
        (security.stamp(), row["id"]),
    )
    session_id = security.new_session_id()
    conn.execute(
        "INSERT INTO sessions (id, user_id, created_at, expires_at, device) VALUES (?, ?, ?, ?, ?)",
        (session_id, row["id"], security.stamp(), security.later(hours=SESSION_HOURS), device[:160]),
    )
    conn.commit()
    log_login(conn, "login", row["id"], row["username"], device)
    return get_user(conn, row["id"]), security.sign(session_id)


def user_for_token(conn, token):
    session_id = security.unsign(token)
    if session_id is None:
        return None
    row = conn.execute(
        "SELECT u.*, s.id AS session_id, s.expires_at AS session_expires FROM sessions s "
        "JOIN users u ON u.id = s.user_id WHERE s.id = ?",
        (session_id,),
    ).fetchone()
    if row is None:
        return None
    if row["session_expires"] <= security.stamp():
        conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
        conn.commit()
        return None
    if row["status"] != "active":
        return None
    return row


def refreshed(conn, user_row):
    return conn.execute(
        "SELECT u.*, ? AS session_id FROM users u WHERE u.id = ?", (user_row["session_id"], user_row["id"])
    ).fetchone()


def logout(conn, user_row):
    conn.execute("DELETE FROM sessions WHERE id = ?", (user_row["session_id"],))
    conn.commit()
    log_login(conn, "logout", user_row["id"], user_row["username"], "")


def end_all_sessions(conn, user_id, keep=None):
    if keep:
        conn.execute("DELETE FROM sessions WHERE user_id = ? AND id != ?", (user_id, keep))
    else:
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
    conn.commit()


def list_sessions(conn, user_id, current=None):
    rows = conn.execute(
        "SELECT id, created_at, expires_at, device FROM sessions WHERE user_id = ? AND expires_at > ? ORDER BY created_at DESC",
        (user_id, security.stamp()),
    ).fetchall()
    return [
        {
            "id": row["id"][:10],
            "created_at": row["created_at"],
            "expires_at": row["expires_at"],
            "device": row["device"] or "Unknown device",
            "current": row["id"] == current,
        }
        for row in rows
    ]


def change_password(conn, user_row, current_password, new_password):
    if is_demo(user_row):
        raise ValueError("The demo account password cannot be changed")
    if not security.verify_password(current_password, user_row["password_hash"]):
        raise ValueError("Current password is wrong")
    security.check_password(new_password, user_row["username"])
    conn.execute(
        "UPDATE users SET password_hash = ?, reset_hash = NULL, reset_expires = NULL WHERE id = ?",
        (security.hash_password(new_password), user_row["id"]),
    )
    conn.commit()
    end_all_sessions(conn, user_row["id"], keep=user_row["session_id"])


def issue_reset_code(conn, user_id, actor):
    row = get_user(conn, user_id)
    if row is None:
        raise LookupError("User not found")
    if is_demo(row):
        raise ValueError("The demo account password cannot be reset")
    code = security.new_reset_code()
    conn.execute(
        "UPDATE users SET reset_hash = ?, reset_expires = ? WHERE id = ?",
        (security.hash_code(code), security.later(hours=24), user_id),
    )
    conn.commit()
    log_security(conn, "reset_code_issued", user_id, actor["id"], row["username"], "valid for 24 hours")
    return code


def set_password_from_terminal(conn, username, new_password):
    row = conn.execute("SELECT * FROM users WHERE username = ? COLLATE NOCASE", (" ".join(str(username).split()),)).fetchone()
    if row is None:
        raise LookupError("No user with that username")
    security.check_password(new_password, row["username"])
    conn.execute(
        "UPDATE users SET password_hash = ?, reset_hash = NULL, reset_expires = NULL, failed_attempts = 0, locked_until = NULL WHERE id = ?",
        (security.hash_password(new_password), row["id"]),
    )
    conn.commit()
    end_all_sessions(conn, row["id"])
    log_security(conn, "password_reset", row["id"], None, row["username"], "set from the terminal")
    return row["username"]


def reset_with_code(conn, username, code, new_password):
    row = conn.execute("SELECT * FROM users WHERE username = ?", (" ".join(str(username).split()),)).fetchone()
    valid = (
        row is not None
        and row["reset_hash"]
        and row["reset_expires"] > security.stamp()
        and security.hash_code(code) == row["reset_hash"]
    )
    if not valid:
        if row is not None:
            log_security(conn, "reset_failed", row["id"], None, row["username"], "bad or expired code")
        raise AuthError("That reset code is not valid")
    security.check_password(new_password, row["username"])
    conn.execute(
        "UPDATE users SET password_hash = ?, reset_hash = NULL, reset_expires = NULL, failed_attempts = 0, locked_until = NULL WHERE id = ?",
        (security.hash_password(new_password), row["id"]),
    )
    conn.commit()
    end_all_sessions(conn, row["id"])
    log_security(conn, "password_reset", row["id"], None, row["username"], "reset code used")


def set_assistant_personalise(conn, user_id, enabled):
    conn.execute("UPDATE users SET assistant_personalise = ? WHERE id = ?", (1 if enabled else 0, user_id))
    conn.commit()


def update_profile(conn, user_id, name):
    name = " ".join(str(name).split())
    if not name or len(name) > 60:
        raise ValueError("Name is required and must be under 60 characters")
    conn.execute("UPDATE users SET name = ? WHERE id = ?", (name, user_id))
    conn.commit()


def delete_account(conn, user_row, password):
    if is_demo(user_row):
        raise ValueError("The demo account cannot be deleted by its users")
    if not security.verify_password(password, user_row["password_hash"]):
        raise ValueError("Password is wrong")
    if user_row["role"] == "admin":
        admins = conn.execute("SELECT COUNT(*) FROM users WHERE role = 'admin' AND status = 'active'").fetchone()[0]
        if admins <= 1:
            raise ValueError("The only admin cannot delete the account")
    log_security(conn, "account_deleted", user_row["id"], user_row["id"], user_row["username"], "by the user")
    conn.execute("DELETE FROM users WHERE id = ?", (user_row["id"],))
    conn.commit()
    avatar.remove(user_row["id"])


def admin_views_for(conn, user_id, limit=30):
    rows = conn.execute(
        "SELECT e.ts, u.username AS admin FROM security_events e LEFT JOIN users u ON u.id = e.actor_id "
        "WHERE e.kind = 'admin_view' AND e.user_id = ? ORDER BY e.id DESC LIMIT ?",
        (user_id, limit),
    ).fetchall()
    return [{"ts": row["ts"], "admin": row["admin"] or "an admin"} for row in rows]


def activity_for(conn, user_id, limit=100):
    rows = conn.execute(
        "SELECT ts, action, target, result FROM audit_log WHERE user_id = ? ORDER BY id DESC LIMIT ?",
        (user_id, limit),
    ).fetchall()
    return [dict(row) for row in rows]
