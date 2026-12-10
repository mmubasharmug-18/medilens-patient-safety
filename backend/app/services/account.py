import json

from app.services import auth
from app.services.overview import load_medicines, load_patient


def export_user_data(conn, user_row):
    patients = []
    for row in conn.execute("SELECT id FROM patients WHERE user_id = ? ORDER BY id", (user_row["id"],)).fetchall():
        patient = load_patient(conn, row["id"])
        patient["medicines"] = [
            {key: item[key] for key in ("brand", "strength", "dose", "frequency", "times") if key in item}
            for item in load_medicines(conn, row["id"])
        ]
        labs = conn.execute(
            "SELECT test_key, value, unit, taken_on FROM lab_results WHERE patient_id = ? ORDER BY test_key", (row["id"],)
        ).fetchall()
        patient["labs"] = [dict(lab) for lab in labs]
        patients.append(patient)
    chats = conn.execute(
        "SELECT ts, question, answer, confidence FROM chat_messages WHERE user_id = ? ORDER BY id", (user_row["id"],)
    ).fetchall()
    return {
        "account": auth.public_user(user_row),
        "profiles": patients,
        "assistant_history": [dict(chat) for chat in chats],
        "activity": auth.activity_for(conn, user_row["id"], 1000),
    }


def export_json(conn, user_row):
    return json.dumps(export_user_data(conn, user_row), ensure_ascii=False, indent=2, default=str)
