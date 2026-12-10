import argparse
import csv
import json
from pathlib import Path

from app.config import DB_PATH, SCHEMA_VERSION, SEED_DIR
from app.db import connect
from app.services.interactions import SEVERITY_RANK, build_pairs
from app.services.lab_catalog import BY_KEY
from app.services.security import stamp

SCHEMA_FILE = Path(__file__).with_name("schema.sql")


def read_csv(name, required):
    with open(SEED_DIR / name, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = [col for col in required if col not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{name} is missing columns: {', '.join(missing)}")
        rows = []
        for line_no, row in enumerate(reader, start=2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{name} line {line_no} has the wrong number of columns")
            rows.append(row)
        return rows


def load_salts(conn):
    rows = read_csv(
        "salts.csv",
        ["slug", "name", "drug_class", "groups", "kidney_load", "liver_load", "stomach_load", "note"],
    )
    slug_to_id = {}
    groups = {}
    for row in rows:
        cursor = conn.execute(
            "INSERT INTO salts (slug, name, drug_class, kidney_load, liver_load, stomach_load, note) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                row["slug"],
                row["name"],
                row["drug_class"],
                int(row["kidney_load"]),
                int(row["liver_load"]),
                int(row["stomach_load"]),
                row["note"],
            ),
        )
        salt_id = cursor.lastrowid
        slug_to_id[row["slug"]] = salt_id
        for group in filter(None, row["groups"].split("|")):
            conn.execute("INSERT INTO salt_groups (salt_id, group_name) VALUES (?, ?)", (salt_id, group))
            groups.setdefault(group, set()).add(salt_id)
    return slug_to_id, groups


def load_brands(conn, slug_to_id):
    rows = read_csv("brands.csv", ["brand", "salt_slug", "strength", "form"])
    for row in rows:
        conn.execute(
            "INSERT INTO brands (name, salt_id, strength, form) VALUES (?, ?, ?, ?)",
            (row["brand"], slug_to_id[row["salt_slug"]], row["strength"], row["form"]),
        )


def load_interactions(conn, slug_to_id, groups):
    required = ["severity", "effect", "advice", "organs"]
    direct_rows = read_csv("interactions_direct.csv", ["salt_a", "salt_b", *required])
    class_rows = read_csv("interactions_class.csv", ["group_a", "group_b", *required])
    for row in direct_rows + class_rows:
        if row["severity"] not in SEVERITY_RANK:
            raise ValueError(f"Unknown severity: {row['severity']}")
    for row in class_rows:
        for key in ("group_a", "group_b"):
            if row[key] not in groups:
                raise ValueError(f"Unknown group in class rules: {row[key]}")

    pairs = build_pairs(direct_rows, class_rows, groups, slug_to_id)
    for (id_a, id_b), entry in sorted(pairs.items()):
        conn.execute(
            "INSERT INTO interactions (salt_a_id, salt_b_id, severity, effect, advice, organs, evidence) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (id_a, id_b, entry["severity"], entry["effect"], entry["advice"], entry["organs"], entry["evidence"]),
        )


def load_profile_rules(conn, slug_to_id, groups):
    rows = read_csv(
        "profile_rules.csv",
        ["kind", "trigger", "target_kind", "target", "severity", "effect", "advice", "organs", "confidence"],
    )
    for row in rows:
        if row["severity"] not in SEVERITY_RANK:
            raise ValueError(f"Unknown severity: {row['severity']}")
        for name in row["target"].split("|"):
            if row["target_kind"] == "salt" and name not in slug_to_id:
                raise ValueError(f"Unknown salt in profile rules: {name}")
            if row["target_kind"] == "group" and name not in groups:
                raise ValueError(f"Unknown group in profile rules: {name}")
        conn.execute(
            "INSERT INTO profile_rules (kind, trigger, target_kind, target, severity, effect, advice, organs, confidence) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (row["kind"], row["trigger"].lower(), row["target_kind"], row["target"], row["severity"],
             row["effect"], row["advice"], row["organs"], row["confidence"]),
        )


def load_lab_rules(conn, slug_to_id, groups):
    rows = read_csv(
        "lab_rules.csv",
        ["test", "direction", "target_kind", "target", "severity", "effect", "advice", "organs", "confidence"],
    )
    for row in rows:
        if row["test"] not in BY_KEY:
            raise ValueError(f"Unknown lab test in lab rules: {row['test']}")
        if row["severity"] not in SEVERITY_RANK:
            raise ValueError(f"Unknown severity: {row['severity']}")
        for name in row["target"].split("|"):
            if row["target_kind"] == "salt" and name not in slug_to_id:
                raise ValueError(f"Unknown salt in lab rules: {name}")
            if row["target_kind"] == "group" and name not in groups:
                raise ValueError(f"Unknown group in lab rules: {name}")
        conn.execute(
            "INSERT INTO lab_rules (test_key, direction, target_kind, target, severity, effect, advice, organs, confidence) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (row["test"], row["direction"], row["target_kind"], row["target"], row["severity"],
             row["effect"], row["advice"], row["organs"], row["confidence"]),
        )


def load_demo_patient(conn):
    data = json.loads((SEED_DIR / "demo_patient.json").read_text(encoding="utf-8"))
    cursor = conn.execute(
        "INSERT INTO patients (name, age, sex) VALUES (?, ?, ?)",
        (data["name"], data["age"], data["sex"]),
    )
    patient_id = cursor.lastrowid
    for condition in data["conditions"]:
        conn.execute("INSERT INTO patient_conditions (patient_id, condition) VALUES (?, ?)", (patient_id, condition))
    for allergy in data["allergies"]:
        conn.execute("INSERT INTO patient_allergies (patient_id, allergy) VALUES (?, ?)", (patient_id, allergy))
    for item in data["medicines"]:
        brand = conn.execute("SELECT id FROM brands WHERE name = ? COLLATE NOCASE", (item["brand"],)).fetchone()
        if brand is None:
            raise ValueError(f"Demo medicine not found in brands: {item['brand']}")
        med = conn.execute(
            "INSERT INTO patient_medicines (patient_id, brand_id, dose, frequency) VALUES (?, ?, ?, ?)",
            (patient_id, brand["id"], item["dose"], item["frequency"]),
        )
        for time_of_day in item["times"]:
            conn.execute(
                "INSERT INTO dose_times (patient_medicine_id, time_of_day) VALUES (?, ?)",
                (med.lastrowid, time_of_day),
            )
    for lab in data.get("labs", []):
        entry = BY_KEY[lab["test"]]
        conn.execute(
            "INSERT INTO lab_results (patient_id, test_key, value, unit, taken_on) VALUES (?, ?, ?, ?, ?)",
            (patient_id, lab["test"], lab["value"], entry["unit"], data["labs_taken_on"]),
        )


def load_knowledge(conn):
    docs = json.loads((SEED_DIR / "knowledge.json").read_text(encoding="utf-8"))
    stamp_now = stamp()
    for doc in docs:
        conn.execute(
            "INSERT INTO knowledge_docs (title, topic, source, licence, body, body_ur, body_ro, enabled, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)",
            (doc["title"], doc["topic"], doc["source"], doc["licence"], doc["body"], doc.get("body_ur", ""), doc.get("body_ro", ""), stamp_now),
        )


def add_missing_knowledge(conn):
    docs = json.loads((SEED_DIR / "knowledge.json").read_text(encoding="utf-8"))
    have = {row["title"] for row in conn.execute("SELECT title FROM knowledge_docs")}
    stamp_now = stamp()
    added = 0
    for doc in docs:
        if doc["title"] in have:
            continue
        conn.execute(
            "INSERT INTO knowledge_docs (title, topic, source, licence, body, body_ur, body_ro, enabled, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)",
            (doc["title"], doc["topic"], doc["source"], doc["licence"], doc["body"], doc.get("body_ur", ""), doc.get("body_ro", ""), stamp_now),
        )
        added += 1
    if added:
        conn.commit()
    return added


def build_database(path=None):
    target = Path(path) if path else DB_PATH
    if target.exists():
        target.unlink()
    conn = connect(target)
    try:
        conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
        conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
        slug_to_id, groups = load_salts(conn)
        load_brands(conn, slug_to_id)
        load_interactions(conn, slug_to_id, groups)
        load_profile_rules(conn, slug_to_id, groups)
        load_lab_rules(conn, slug_to_id, groups)
        load_demo_patient(conn)
        load_knowledge(conn)
        conn.commit()
    finally:
        conn.close()
    return target


def _stored_version():
    conn = connect(DB_PATH)
    try:
        return conn.execute("PRAGMA user_version").fetchone()[0]
    finally:
        conn.close()


def ensure_database():
    if not DB_PATH.exists() or _stored_version() != SCHEMA_VERSION:
        build_database(DB_PATH)
        return
    conn = connect(DB_PATH)
    try:
        add_missing_knowledge(conn)
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(description="Build the MEDILENS database from the seed files")
    parser.add_argument("--if-missing", action="store_true", help="only build when the database file is missing")
    args = parser.parse_args()
    if args.if_missing:
        ensure_database()
    else:
        build_database(DB_PATH)
    conn = connect(DB_PATH)
    try:
        salts = conn.execute("SELECT COUNT(*) FROM salts").fetchone()[0]
        brands = conn.execute("SELECT COUNT(*) FROM brands").fetchone()[0]
        interactions = conn.execute("SELECT COUNT(*) FROM interactions").fetchone()[0]
    finally:
        conn.close()
    print(f"Database ready at {DB_PATH}: {salts} salts, {brands} brands, {interactions} interactions")


if __name__ == "__main__":
    main()
