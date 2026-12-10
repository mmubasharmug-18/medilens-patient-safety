import csv
import io
import shutil
import sqlite3

from app.config import BACKUP_DIR, DB_PATH, SCHEMA_VERSION
from app.services import auth, llm, retrieval, security
from app.services.overview import load_medicines, load_patient
from app.services.safety import collect_alerts

SEVERITIES = ("minor", "moderate", "major")
TOPICS = ("emergency", "medicine habits", "diet", "general")


def _count(conn, sql, params=()):
    return conn.execute(sql, params).fetchone()[0]


def _today():
    return security.stamp()[:10]


def dashboard(conn):
    alerts = 0
    for row in conn.execute("SELECT id FROM patients WHERE user_id IS NOT NULL").fetchall():
        patient = load_patient(conn, row["id"])
        alerts += len(collect_alerts(conn, patient, load_medicines(conn, row["id"])))
    return {
        "users": _count(conn, "SELECT COUNT(*) FROM users"),
        "admins": _count(conn, "SELECT COUNT(*) FROM users WHERE role = 'admin'"),
        "signed_in_now": _count(
            conn, "SELECT COUNT(DISTINCT user_id) FROM sessions WHERE expires_at > ?", (security.stamp(),)
        ),
        "logins_today": _count(
            conn, "SELECT COUNT(*) FROM login_history WHERE event = 'login' AND ts >= ?", (_today(),)
        ),
        "failed_logins_today": _count(
            conn, "SELECT COUNT(*) FROM login_history WHERE event = 'failed' AND ts >= ?", (_today(),)
        ),
        "alerts_raised": alerts,
        "medicines": _count(
            conn, "SELECT COUNT(*) FROM patient_medicines pm JOIN patients p ON p.id = pm.patient_id WHERE p.user_id IS NOT NULL"
        ),
        "medicines_checked": _count(conn, "SELECT COUNT(*) FROM audit_log WHERE action = 'check.run'"),
        "chatbot_questions": _count(conn, "SELECT COUNT(*) FROM audit_log WHERE action = 'assistant.ask'"),
    }


def _status_of(row):
    if row["status"] == "disabled":
        return "disabled"
    if row["locked_until"] and row["locked_until"] > security.stamp():
        return "locked"
    return "active"


def list_users(conn, query="", status=""):
    rows = conn.execute(
        "SELECT u.*, "
        "(SELECT COUNT(*) FROM patients p WHERE p.user_id = u.id) AS profiles, "
        "(SELECT COUNT(*) FROM patient_medicines pm JOIN patients p ON p.id = pm.patient_id WHERE p.user_id = u.id) AS medicines "
        "FROM users u WHERE (u.username LIKE ? OR u.name LIKE ?) ORDER BY u.id",
        (f"%{query}%", f"%{query}%"),
    ).fetchall()
    users = []
    for row in rows:
        state = _status_of(row)
        if status and state != status:
            continue
        users.append(
            {
                "id": row["id"],
                "username": row["username"],
                "name": row["name"],
                "role": row["role"],
                "status": state,
                "created_at": row["created_at"],
                "last_login": row["last_login"],
                "profiles": row["profiles"],
                "medicines": row["medicines"],
            }
        )
    return users


def user_detail(conn, user_id, admin):
    row = auth.get_user(conn, user_id)
    if row is None:
        raise LookupError("User not found")
    auth.log_security(conn, "admin_view", user_id, admin["id"], row["username"], f"viewed by {admin['username']}")
    profiles = []
    for item in conn.execute("SELECT id FROM patients WHERE user_id = ? ORDER BY id", (user_id,)).fetchall():
        patient = load_patient(conn, item["id"])
        medicines = load_medicines(conn, item["id"])
        alerts = collect_alerts(conn, patient, medicines)
        profiles.append(
            {
                "id": patient["id"],
                "name": patient["name"],
                "age": patient["age"],
                "sex": patient["sex"],
                "conditions": patient["conditions"],
                "allergies": patient["allergies"],
                "medicines": [f"{m['brand']} {m['strength']}" for m in medicines],
                "alerts": [{"severity": a["severity"], "title": " + ".join(a["medicines"])} for a in alerts[:10]],
                "alert_count": len(alerts),
                "labs": [
                    dict(lab)
                    for lab in conn.execute(
                        "SELECT test_key, value, unit, taken_on FROM lab_results WHERE patient_id = ?", (patient["id"],)
                    ).fetchall()
                ],
            }
        )
    chats = conn.execute(
        "SELECT ts, question, confidence, emergency FROM chat_messages WHERE user_id = ? ORDER BY id DESC LIMIT 30",
        (user_id,),
    ).fetchall()
    return {
        "user": {
            "id": row["id"],
            "username": row["username"],
            "name": row["name"],
            "role": row["role"],
            "status": _status_of(row),
            "created_at": row["created_at"],
            "last_login": row["last_login"],
        },
        "profiles": profiles,
        "assistant_history": [dict(chat) for chat in chats],
        "uploads": [
            dict(item)
            for item in conn.execute(
                "SELECT ts, action, target FROM audit_log WHERE user_id = ? AND action IN ('lab.upload', 'prescription.read', 'pill.identify') ORDER BY id DESC LIMIT 20",
                (user_id,),
            ).fetchall()
        ],
    }


def _active_admins(conn, excluding=None):
    sql = "SELECT COUNT(*) FROM users WHERE role = 'admin' AND status = 'active'"
    params = ()
    if excluding is not None:
        sql += " AND id != ?"
        params = (excluding,)
    return _count(conn, sql, params)


def _target(conn, user_id):
    row = auth.get_user(conn, user_id)
    if row is None:
        raise LookupError("User not found")
    return row


def create_user(conn, admin, username, name, password, role):
    user_id = auth.create_user(conn, username, name, password, role)
    auth.log_action(conn, admin, "admin.create_user", username)
    auth.log_security(conn, "user_created", user_id, admin["id"], username, f"role {role}")
    return user_id


def set_status(conn, admin, user_id, disabled):
    row = _target(conn, user_id)
    if disabled:
        if row["id"] == admin["id"]:
            raise ValueError("You cannot disable your own account")
        if row["role"] == "admin" and _active_admins(conn, excluding=row["id"]) == 0:
            raise ValueError("At least one active admin must remain")
    conn.execute("UPDATE users SET status = ? WHERE id = ?", ("disabled" if disabled else "active", user_id))
    conn.commit()
    if disabled:
        auth.end_all_sessions(conn, user_id)
    kind = "user_disabled" if disabled else "user_enabled"
    auth.log_security(conn, kind, user_id, admin["id"], row["username"])
    auth.log_action(conn, admin, f"admin.{kind}", row["username"])


def unlock(conn, admin, user_id):
    row = _target(conn, user_id)
    conn.execute("UPDATE users SET locked_until = NULL, failed_attempts = 0 WHERE id = ?", (user_id,))
    conn.commit()
    auth.log_security(conn, "account_unlocked", user_id, admin["id"], row["username"])
    auth.log_action(conn, admin, "admin.unlock", row["username"])


def set_role(conn, admin, user_id, role):
    row = _target(conn, user_id)
    if role not in auth.ROLES:
        raise ValueError("Role must be user or admin")
    if row["id"] == admin["id"]:
        raise ValueError("You cannot change your own role")
    if auth.is_demo(row):
        raise ValueError("The demo account must stay a normal user")
    if row["role"] == "admin" and role != "admin" and _active_admins(conn, excluding=row["id"]) == 0:
        raise ValueError("At least one active admin must remain")
    conn.execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))
    conn.commit()
    auth.end_all_sessions(conn, user_id)
    auth.log_security(conn, "role_changed", user_id, admin["id"], row["username"], f"{row['role']} to {role}")
    auth.log_action(conn, admin, "admin.role", f"{row['username']} to {role}")


def delete_user(conn, admin, user_id):
    row = _target(conn, user_id)
    if row["id"] == admin["id"]:
        raise ValueError("You cannot delete your own account here. Use My Account")
    if row["role"] == "admin" and _active_admins(conn, excluding=row["id"]) == 0:
        raise ValueError("At least one active admin must remain")
    auth.log_security(conn, "user_deleted", None, admin["id"], row["username"], "deleted by admin")
    auth.log_action(conn, admin, "admin.delete_user", row["username"])
    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()


def issue_code(conn, admin, user_id):
    code = auth.issue_reset_code(conn, user_id, admin)
    auth.log_action(conn, admin, "admin.reset_code", auth.get_user(conn, user_id)["username"])
    return code


def _filters(user_id, action, date_from, date_to):
    clauses = []
    params = []
    if user_id:
        clauses.append("user_id = ?")
        params.append(user_id)
    if action:
        clauses.append("action LIKE ?")
        params.append(f"%{action}%")
    if date_from:
        clauses.append("ts >= ?")
        params.append(date_from)
    if date_to:
        clauses.append("ts < ?")
        params.append(date_to + "T99")
    where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    return where, params


def activity(conn, user_id=None, action="", date_from="", date_to="", limit=200):
    where, params = _filters(user_id, action, date_from, date_to)
    rows = conn.execute(
        f"SELECT id, ts, user_id, username, action, target, result FROM audit_log {where} ORDER BY id DESC LIMIT ?",
        (*params, limit),
    ).fetchall()
    return [dict(row) for row in rows]


def activity_csv(conn, user_id=None, action="", date_from="", date_to=""):
    rows = activity(conn, user_id, action, date_from, date_to, limit=100000)
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["time", "user_id", "username", "action", "target", "result"])
    for row in rows:
        writer.writerow([row["ts"], row["user_id"], row["username"], row["action"], _safe_cell(row["target"]), row["result"]])
    return buffer.getvalue()


def _safe_cell(value):
    text = str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text


def login_history(conn, limit=200):
    rows = conn.execute(
        "SELECT ts, user_id, username, event, device FROM login_history ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    return [dict(row) for row in rows]


def security_events(conn, limit=200):
    rows = conn.execute(
        "SELECT e.ts, e.kind, e.username, e.detail, a.username AS actor "
        "FROM security_events e LEFT JOIN users a ON a.id = e.actor_id ORDER BY e.id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    return [dict(row) for row in rows]


def active_sessions(conn):
    rows = conn.execute(
        "SELECT s.rowid AS handle, s.created_at, s.expires_at, s.device, u.username FROM sessions s "
        "JOIN users u ON u.id = s.user_id WHERE s.expires_at > ? ORDER BY s.created_at DESC",
        (security.stamp(),),
    ).fetchall()
    return [dict(row) for row in rows]


def end_session(conn, admin, handle):
    row = conn.execute(
        "SELECT s.rowid AS handle, u.username FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.rowid = ?",
        (handle,),
    ).fetchone()
    if row is None:
        raise LookupError("Session not found")
    conn.execute("DELETE FROM sessions WHERE rowid = ?", (handle,))
    conn.commit()
    auth.log_security(conn, "session_ended", None, admin["id"], row["username"], "ended by admin")
    auth.log_action(conn, admin, "admin.end_session", row["username"])


def list_interactions(conn, query="", verified=None, limit=150):
    sql = (
        "SELECT i.id, a.name AS salt_a, b.name AS salt_b, i.severity, i.effect, i.advice, i.organs, i.evidence, "
        "i.verified, i.verified_source FROM interactions i "
        "JOIN salts a ON a.id = i.salt_a_id JOIN salts b ON b.id = i.salt_b_id "
        "WHERE (a.name LIKE ? OR b.name LIKE ?)"
    )
    params = [f"%{query}%", f"%{query}%"]
    if verified is not None:
        sql += " AND i.verified = ?"
        params.append(1 if verified else 0)
    sql += " ORDER BY i.verified, i.evidence DESC, a.name, b.name LIMIT ?"
    params.append(limit)
    rows = conn.execute(sql, params).fetchall()
    return [{**dict(row), "verified": bool(row["verified"])} for row in rows]


def verification_summary(conn):
    return {
        "total": _count(conn, "SELECT COUNT(*) FROM interactions"),
        "verified": _count(conn, "SELECT COUNT(*) FROM interactions WHERE verified = 1"),
    }


def update_interaction(conn, admin, interaction_id, severity, effect, advice, organs):
    if severity not in SEVERITIES:
        raise ValueError("Severity must be minor, moderate or major")
    if not effect.strip() or not advice.strip():
        raise ValueError("Effect and advice are required")
    cursor = conn.execute(
        "UPDATE interactions SET severity = ?, effect = ?, advice = ?, organs = ?, verified = 0, verified_source = '' WHERE id = ?",
        (severity, effect.strip(), advice.strip(), organs.strip(), interaction_id),
    )
    if cursor.rowcount == 0:
        raise LookupError("Interaction not found")
    conn.commit()
    auth.log_action(conn, admin, "admin.edit_interaction", f"interaction {interaction_id}")


def verify_interaction(conn, admin, interaction_id, verified, source):
    if verified and not source.strip():
        raise ValueError("Write the public source you checked, for example a page name or link")
    cursor = conn.execute(
        "UPDATE interactions SET verified = ?, verified_source = ? WHERE id = ?",
        (1 if verified else 0, source.strip() if verified else "", interaction_id),
    )
    if cursor.rowcount == 0:
        raise LookupError("Interaction not found")
    conn.commit()
    auth.log_action(conn, admin, "admin.verify_interaction", f"interaction {interaction_id}")


def add_interaction(conn, admin, salt_a_id, salt_b_id, severity, effect, advice, organs):
    if severity not in SEVERITIES:
        raise ValueError("Severity must be minor, moderate or major")
    if salt_a_id == salt_b_id:
        raise ValueError("Choose two different salts")
    if not effect.strip() or not advice.strip():
        raise ValueError("Effect and advice are required")
    for salt_id in (salt_a_id, salt_b_id):
        if conn.execute("SELECT 1 FROM salts WHERE id = ?", (salt_id,)).fetchone() is None:
            raise LookupError("Salt not found")
    low, high = sorted((salt_a_id, salt_b_id))
    if conn.execute("SELECT 1 FROM interactions WHERE salt_a_id = ? AND salt_b_id = ?", (low, high)).fetchone():
        raise ValueError("That pair already exists. Edit it instead")
    cursor = conn.execute(
        "INSERT INTO interactions (salt_a_id, salt_b_id, severity, effect, advice, organs, evidence) VALUES (?, ?, ?, ?, ?, ?, 'direct')",
        (low, high, severity, effect.strip(), advice.strip(), organs.strip()),
    )
    conn.commit()
    auth.log_action(conn, admin, "admin.add_interaction", f"{low} + {high}")
    return cursor.lastrowid


def list_salts(conn):
    return [dict(row) for row in conn.execute("SELECT id, name, drug_class FROM salts ORDER BY name").fetchall()]


def add_brand(conn, admin, name, salt_id, strength, form):
    name = " ".join(name.split())
    strength = " ".join(strength.split())
    form = " ".join(form.split())
    if not name or not strength or not form:
        raise ValueError("Brand name, strength and form are required")
    if conn.execute("SELECT 1 FROM salts WHERE id = ?", (salt_id,)).fetchone() is None:
        raise LookupError("Salt not found")
    try:
        cursor = conn.execute(
            "INSERT INTO brands (name, salt_id, strength, form) VALUES (?, ?, ?, ?)", (name, salt_id, strength, form)
        )
    except sqlite3.IntegrityError:
        raise ValueError("That brand and strength already exist")
    conn.commit()
    auth.log_action(conn, admin, "admin.add_brand", f"{name} {strength}")
    return cursor.lastrowid


def list_knowledge(conn):
    rows = conn.execute(
        "SELECT id, title, topic, source, licence, body, body_ur, body_ro, enabled, updated_at FROM knowledge_docs ORDER BY id"
    ).fetchall()
    return [{**dict(row), "enabled": bool(row["enabled"])} for row in rows]


def _check_doc(title, topic, source, licence, body):
    title = " ".join(title.split())
    if not title or len(title) > 120:
        raise ValueError("Title is required and must be under 120 characters")
    if topic not in TOPICS:
        raise ValueError("Topic must be one of: " + ", ".join(TOPICS))
    if len(body.strip()) < 40:
        raise ValueError("The document text is too short")
    if len(body) > 20000:
        raise ValueError("The document text is too long")
    if not source.strip() or not licence.strip():
        raise ValueError("Record the source and the licence of every document")
    return title


def add_knowledge(conn, admin, title, topic, source, licence, body, body_ur="", body_ro=""):
    title = _check_doc(title, topic, source, licence, body)
    cursor = conn.execute(
        "INSERT INTO knowledge_docs (title, topic, source, licence, body, body_ur, body_ro, enabled, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)",
        (title, topic, source.strip(), licence.strip(), body.strip(), body_ur.strip(), body_ro.strip(), security.stamp()),
    )
    conn.commit()
    retrieval.invalidate()
    auth.log_action(conn, admin, "admin.add_knowledge", title)
    return cursor.lastrowid


def update_knowledge(conn, admin, doc_id, title, topic, source, licence, body, enabled, body_ur="", body_ro=""):
    title = _check_doc(title, topic, source, licence, body)
    cursor = conn.execute(
        "UPDATE knowledge_docs SET title = ?, topic = ?, source = ?, licence = ?, body = ?, body_ur = ?, body_ro = ?, enabled = ?, updated_at = ? WHERE id = ?",
        (title, topic, source.strip(), licence.strip(), body.strip(), body_ur.strip(), body_ro.strip(), 1 if enabled else 0, security.stamp(), doc_id),
    )
    if cursor.rowcount == 0:
        raise LookupError("Document not found")
    conn.commit()
    retrieval.invalidate()
    auth.log_action(conn, admin, "admin.edit_knowledge", title)


def delete_knowledge(conn, admin, doc_id):
    row = conn.execute("SELECT title FROM knowledge_docs WHERE id = ?", (doc_id,)).fetchone()
    if row is None:
        raise LookupError("Document not found")
    conn.execute("DELETE FROM knowledge_docs WHERE id = ?", (doc_id,))
    conn.commit()
    retrieval.invalidate()
    auth.log_action(conn, admin, "admin.delete_knowledge", row["title"])


def rebuild_index(conn, admin):
    retrieval.invalidate()
    index = retrieval.get_index(conn)
    auth.log_action(conn, admin, "admin.rebuild_index", f"{len(index['chunks'])} passages")
    return {"passages": len(index["chunks"])}


def list_backups():
    if not BACKUP_DIR.exists():
        return []
    items = []
    for file in sorted(BACKUP_DIR.glob("medilens-*.db"), reverse=True):
        items.append({"name": file.name, "size": file.stat().st_size, "modified": int(file.stat().st_mtime)})
    return items


def system_health(conn):
    usage = shutil.disk_usage(DB_PATH.parent)
    backups = list_backups()
    return {
        "model": llm.status(),
        "database_bytes": DB_PATH.stat().st_size if DB_PATH.exists() else 0,
        "disk_free_bytes": usage.free,
        "disk_total_bytes": usage.total,
        "last_backup": backups[0] if backups else None,
        "backups": backups[:10],
        "password_hashing": security.hash_scheme(),
        "knowledge_passages": len(retrieval.get_index(conn)["chunks"]),
        "interactions": verification_summary(conn),
    }


def backup(conn, admin):
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    name = "medilens-" + security.stamp().replace(":", "").replace("-", "") + ".db"
    target = BACKUP_DIR / name
    destination = sqlite3.connect(str(target))
    try:
        conn.backup(destination)
    finally:
        destination.close()
    auth.log_action(conn, admin, "admin.backup", name)
    return name


def restore(conn, admin, name):
    source = BACKUP_DIR / name
    if (
        not name.startswith("medilens-")
        or not name.endswith(".db")
        or "/" in name
        or "\\" in name
        or not source.exists()
    ):
        raise LookupError("Backup not found")
    snapshot = sqlite3.connect(str(source))
    try:
        if snapshot.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION:
            raise ValueError("That backup was made by a different version of MEDILENS")
        snapshot.backup(conn)
    finally:
        snapshot.close()
    retrieval.invalidate()
    auth.log_action(conn, admin, "admin.restore", name)
