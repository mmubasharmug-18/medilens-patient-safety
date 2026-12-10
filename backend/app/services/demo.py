from app.config import DEMO_ENABLED, DEMO_PASSWORD, DEMO_USERNAME
from app.services import auth
from app.services.sample import copy_sample_patient


def ensure_demo_account(conn):
    if not DEMO_ENABLED:
        return
    row = conn.execute("SELECT id FROM users WHERE username = ?", (DEMO_USERNAME,)).fetchone()
    user_id = row["id"] if row else auth.create_user(conn, DEMO_USERNAME, "Demo Patient", DEMO_PASSWORD, "user")
    has = conn.execute("SELECT 1 FROM patients WHERE user_id = ? LIMIT 1", (user_id,)).fetchone()
    if not has:
        copy_sample_patient(conn, user_id)
