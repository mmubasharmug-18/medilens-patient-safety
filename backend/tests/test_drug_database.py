import pytest


def pair(conn, slug_a, slug_b):
    ids = {
        row["slug"]: row["id"]
        for row in conn.execute("SELECT id, slug FROM salts WHERE slug IN (?, ?)", (slug_a, slug_b))
    }
    low, high = sorted((ids[slug_a], ids[slug_b]))
    return conn.execute(
        "SELECT severity, evidence FROM interactions WHERE salt_a_id = ? AND salt_b_id = ?", (low, high)
    ).fetchone()


def test_database_has_reasonable_size(conn):
    salts = conn.execute("SELECT COUNT(*) FROM salts").fetchone()[0]
    brands = conn.execute("SELECT COUNT(*) FROM brands").fetchone()[0]
    interactions = conn.execute("SELECT COUNT(*) FROM interactions").fetchone()[0]
    assert salts >= 60
    assert brands >= 100
    assert interactions >= 300


def test_every_salt_has_at_least_one_brand(conn):
    rows = conn.execute(
        "SELECT s.slug FROM salts s LEFT JOIN brands b ON b.salt_id = s.id GROUP BY s.id HAVING COUNT(b.id) = 0"
    ).fetchall()
    assert [row["slug"] for row in rows] == []


def test_interaction_pairs_are_ordered_and_unique(conn):
    bad = conn.execute("SELECT COUNT(*) FROM interactions WHERE salt_a_id >= salt_b_id").fetchone()[0]
    assert bad == 0


@pytest.mark.parametrize(
    "slug_a, slug_b, severity",
    [
        ("warfarin", "diclofenac", "major"),
        ("warfarin", "aspirin", "major"),
        ("diclofenac", "ibuprofen", "major"),
        ("sildenafil", "isosorbide_mononitrate", "major"),
        ("clarithromycin", "simvastatin", "major"),
        ("clarithromycin", "domperidone", "major"),
        ("lisinopril", "losartan", "major"),
        ("lisinopril", "spironolactone", "major"),
        ("tramadol", "diazepam", "major"),
        ("sertraline", "tramadol", "major"),
        ("diclofenac", "lisinopril", "moderate"),
        ("diclofenac", "metformin", "moderate"),
        ("clopidogrel", "omeprazole", "moderate"),
        ("azithromycin", "ondansetron", "moderate"),
        ("diclofenac", "amlodipine", "minor"),
    ],
)
def test_known_interactions_are_caught(conn, slug_a, slug_b, severity):
    row = pair(conn, slug_a, slug_b)
    assert row is not None
    assert row["severity"] == severity


def test_direct_rule_beats_weaker_class_rule(conn):
    row = pair(conn, "clarithromycin", "domperidone")
    assert row["severity"] == "major"
    assert row["evidence"] == "direct"


def test_unrelated_medicines_have_no_interaction(conn):
    assert pair(conn, "paracetamol", "cetirizine") is None
    assert pair(conn, "amlodipine", "montelukast") is None


def test_brand_lookup_matches_salt(conn):
    row = conn.execute(
        "SELECT s.slug FROM brands b JOIN salts s ON s.id = b.salt_id WHERE b.name = 'Panadol'"
    ).fetchone()
    assert row["slug"] == "paracetamol"
    voltaren = conn.execute(
        "SELECT s.slug FROM brands b JOIN salts s ON s.id = b.salt_id WHERE b.name = 'Voltaren'"
    ).fetchone()
    assert voltaren["slug"] == "diclofenac"


def test_same_salt_has_many_brands(conn):
    count = conn.execute(
        "SELECT COUNT(*) FROM brands b JOIN salts s ON s.id = b.salt_id WHERE s.slug = 'diclofenac'"
    ).fetchone()[0]
    assert count >= 3
