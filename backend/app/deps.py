from fastapi import Depends, HTTPException, Request

from app.config import COOKIE_NAME
from app.db import get_db
from app.services import auth


def current_user(request: Request, conn=Depends(get_db)):
    row = auth.user_for_token(conn, request.cookies.get(COOKIE_NAME))
    if row is None:
        raise HTTPException(status_code=401, detail="Please sign in")
    return row


def require_admin(user=Depends(current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access only")
    return user


def owned_patient(patient_id: int | None = None, user=Depends(current_user), conn=Depends(get_db)):
    if patient_id is None:
        row = conn.execute(
            "SELECT id FROM patients WHERE user_id = ? ORDER BY id LIMIT 1", (user["id"],)
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="No profile found")
        return row["id"]
    row = conn.execute("SELECT 1 FROM patients WHERE id = ? AND user_id = ?", (patient_id, user["id"])).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient_id
