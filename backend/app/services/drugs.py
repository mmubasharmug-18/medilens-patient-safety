import difflib


def _escape_like(text):
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def search_drugs(conn, query, limit=30):
    text = query.strip()
    if not text:
        return []
    escaped = _escape_like(text)
    rows = conn.execute(
        "SELECT b.id AS brand_id, b.name AS brand, b.strength, b.form, "
        "s.id AS salt_id, s.name AS salt, s.drug_class "
        "FROM brands b JOIN salts s ON s.id = b.salt_id "
        "WHERE b.name LIKE ? ESCAPE '\\' OR s.name LIKE ? ESCAPE '\\' "
        "ORDER BY (b.name LIKE ? ESCAPE '\\') DESC, b.name COLLATE NOCASE, b.strength "
        "LIMIT ?",
        (f"%{escaped}%", f"%{escaped}%", f"{escaped}%", limit),
    ).fetchall()
    return [dict(row) for row in rows]


def database_counts(conn):
    return {
        "salts": conn.execute("SELECT COUNT(*) FROM salts").fetchone()[0],
        "brands": conn.execute("SELECT COUNT(*) FROM brands").fetchone()[0],
        "interactions": conn.execute("SELECT COUNT(*) FROM interactions").fetchone()[0],
    }


def match_drugs(conn, query, limit=12):
    text = query.strip()
    if not text:
        return {"results": [], "fuzzy": False}
    results = search_drugs(conn, text, limit)
    if results:
        return {"results": results, "fuzzy": False}

    names = {}
    for row in conn.execute("SELECT b.name AS brand, s.name AS salt FROM brands b JOIN salts s ON s.id = b.salt_id"):
        names[row["brand"].lower()] = row["brand"]
        names[row["salt"].lower()] = row["salt"]
    close = difflib.get_close_matches(text.lower(), list(names), n=3, cutoff=0.7)
    collected = []
    seen = set()
    for key in close:
        for item in search_drugs(conn, names[key], limit):
            if item["brand_id"] not in seen:
                seen.add(item["brand_id"])
                collected.append(item)
    return {"results": collected[:limit], "fuzzy": bool(collected)}


def same_salt_brands(conn, salt_id, exclude_name="", limit=8):
    rows = conn.execute(
        "SELECT DISTINCT name FROM brands WHERE salt_id = ? AND name != ? COLLATE NOCASE ORDER BY name COLLATE NOCASE LIMIT ?",
        (salt_id, exclude_name, limit),
    ).fetchall()
    return [row["name"] for row in rows]
