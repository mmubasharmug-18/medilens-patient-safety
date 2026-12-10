CREATE TABLE salts (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    drug_class TEXT NOT NULL,
    kidney_load INTEGER NOT NULL DEFAULT 0 CHECK (kidney_load BETWEEN 0 AND 3),
    liver_load INTEGER NOT NULL DEFAULT 0 CHECK (liver_load BETWEEN 0 AND 3),
    stomach_load INTEGER NOT NULL DEFAULT 0 CHECK (stomach_load BETWEEN 0 AND 3),
    note TEXT NOT NULL DEFAULT ''
);

CREATE TABLE salt_groups (
    salt_id INTEGER NOT NULL REFERENCES salts(id) ON DELETE CASCADE,
    group_name TEXT NOT NULL,
    PRIMARY KEY (salt_id, group_name)
);

CREATE TABLE brands (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    salt_id INTEGER NOT NULL REFERENCES salts(id) ON DELETE CASCADE,
    strength TEXT NOT NULL,
    form TEXT NOT NULL,
    UNIQUE (name, strength)
);

CREATE INDEX idx_brands_name ON brands(name COLLATE NOCASE);
CREATE INDEX idx_brands_salt ON brands(salt_id);

CREATE TABLE interactions (
    id INTEGER PRIMARY KEY,
    salt_a_id INTEGER NOT NULL REFERENCES salts(id) ON DELETE CASCADE,
    salt_b_id INTEGER NOT NULL REFERENCES salts(id) ON DELETE CASCADE,
    severity TEXT NOT NULL CHECK (severity IN ('minor', 'moderate', 'major')),
    effect TEXT NOT NULL,
    advice TEXT NOT NULL,
    organs TEXT NOT NULL DEFAULT '',
    evidence TEXT NOT NULL CHECK (evidence IN ('direct', 'class')),
    verified INTEGER NOT NULL DEFAULT 0,
    verified_source TEXT NOT NULL DEFAULT '',
    CHECK (salt_a_id < salt_b_id),
    UNIQUE (salt_a_id, salt_b_id)
);

CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
    name TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
    status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'disabled')),
    failed_attempts INTEGER NOT NULL DEFAULT 0,
    locked_until TEXT,
    reset_hash TEXT,
    reset_expires TEXT,
    assistant_personalise INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    last_login TEXT
);

CREATE TABLE sessions (
    id TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    device TEXT NOT NULL DEFAULT ''
);

CREATE TABLE audit_log (
    id INTEGER PRIMARY KEY,
    ts TEXT NOT NULL,
    user_id INTEGER,
    username TEXT NOT NULL DEFAULT '',
    action TEXT NOT NULL,
    target TEXT NOT NULL DEFAULT '',
    result TEXT NOT NULL DEFAULT 'ok'
);

CREATE INDEX idx_audit_user ON audit_log(user_id);
CREATE INDEX idx_audit_ts ON audit_log(ts);

CREATE TABLE login_history (
    id INTEGER PRIMARY KEY,
    ts TEXT NOT NULL,
    user_id INTEGER,
    username TEXT NOT NULL DEFAULT '',
    event TEXT NOT NULL CHECK (event IN ('login', 'logout', 'failed')),
    device TEXT NOT NULL DEFAULT ''
);

CREATE TABLE security_events (
    id INTEGER PRIMARY KEY,
    ts TEXT NOT NULL,
    kind TEXT NOT NULL,
    user_id INTEGER,
    actor_id INTEGER,
    username TEXT NOT NULL DEFAULT '',
    detail TEXT NOT NULL DEFAULT ''
);

CREATE TABLE knowledge_docs (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    topic TEXT NOT NULL DEFAULT 'general',
    source TEXT NOT NULL DEFAULT '',
    licence TEXT NOT NULL DEFAULT '',
    body TEXT NOT NULL,
    body_ur TEXT NOT NULL DEFAULT '',
    body_ro TEXT NOT NULL DEFAULT '',
    enabled INTEGER NOT NULL DEFAULT 1,
    updated_at TEXT NOT NULL
);

CREATE TABLE chat_sessions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE chat_messages (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    session_id INTEGER REFERENCES chat_sessions(id) ON DELETE CASCADE,
    language TEXT NOT NULL DEFAULT 'en',
    ts TEXT NOT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    confidence TEXT NOT NULL DEFAULT 'low',
    emergency INTEGER NOT NULL DEFAULT 0,
    sources TEXT NOT NULL DEFAULT '[]'
);

CREATE TABLE patients (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    age INTEGER NOT NULL,
    sex TEXT NOT NULL
);

CREATE TABLE patient_conditions (
    patient_id INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    condition TEXT NOT NULL
);

CREATE TABLE patient_allergies (
    patient_id INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    allergy TEXT NOT NULL
);

CREATE TABLE patient_medicines (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    brand_id INTEGER NOT NULL REFERENCES brands(id),
    dose TEXT NOT NULL,
    frequency TEXT NOT NULL
);

CREATE TABLE dose_times (
    id INTEGER PRIMARY KEY,
    patient_medicine_id INTEGER NOT NULL REFERENCES patient_medicines(id) ON DELETE CASCADE,
    time_of_day TEXT NOT NULL
);

CREATE TABLE profile_rules (
    id INTEGER PRIMARY KEY,
    kind TEXT NOT NULL CHECK (kind IN ('allergy', 'condition', 'age')),
    trigger TEXT NOT NULL,
    target_kind TEXT NOT NULL CHECK (target_kind IN ('salt', 'group')),
    target TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('minor', 'moderate', 'major')),
    effect TEXT NOT NULL,
    advice TEXT NOT NULL,
    organs TEXT NOT NULL DEFAULT '',
    confidence TEXT NOT NULL CHECK (confidence IN ('High', 'Medium'))
);

CREATE TABLE lab_results (
    patient_id INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    test_key TEXT NOT NULL,
    value REAL NOT NULL,
    unit TEXT NOT NULL DEFAULT '',
    ref_low REAL,
    ref_high REAL,
    taken_on TEXT NOT NULL,
    PRIMARY KEY (patient_id, test_key)
);

CREATE TABLE lab_rules (
    id INTEGER PRIMARY KEY,
    test_key TEXT NOT NULL,
    direction TEXT NOT NULL CHECK (direction IN ('high', 'low')),
    target_kind TEXT NOT NULL CHECK (target_kind IN ('salt', 'group')),
    target TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('minor', 'moderate', 'major')),
    effect TEXT NOT NULL,
    advice TEXT NOT NULL,
    organs TEXT NOT NULL DEFAULT '',
    confidence TEXT NOT NULL CHECK (confidence IN ('High', 'Medium'))
);

CREATE TABLE dose_log (
    id INTEGER PRIMARY KEY,
    patient_medicine_id INTEGER NOT NULL REFERENCES patient_medicines(id) ON DELETE CASCADE,
    time_of_day TEXT NOT NULL,
    taken_on TEXT NOT NULL,
    UNIQUE (patient_medicine_id, time_of_day, taken_on)
);

CREATE TABLE patient_settings (
    patient_id INTEGER PRIMARY KEY REFERENCES patients(id) ON DELETE CASCADE,
    ramadan INTEGER NOT NULL DEFAULT 0,
    suhoor TEXT NOT NULL DEFAULT '05:00',
    iftar TEXT NOT NULL DEFAULT '18:00'
);
