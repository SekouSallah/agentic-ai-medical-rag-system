"""Initialize data directory, sqlite database and vector_store directory without external deps.
Creates SQLite database and tables matching the SQLAlchemy models used by the project.
"""
import os
import sqlite3
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(ROOT, 'data')
DB_PATH = os.path.join(DATA_DIR, 'medical_knowledge.db')
VECTOR_DIR = os.path.join(DATA_DIR, 'vector_store')

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(VECTOR_DIR, exist_ok=True)

print(f"Ensured directories: {DATA_DIR}, {VECTOR_DIR}")

# SQL statements to create tables
schema_sql = r"""
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS diseases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    description TEXT NOT NULL,
    icd_code TEXT UNIQUE,
    severity TEXT,
    prevalence TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS symptoms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    description TEXT NOT NULL,
    severity TEXT,
    body_system TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS treatments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    description TEXT NOT NULL,
    type TEXT,
    duration TEXT,
    effectiveness REAL,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS medications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    generic_name TEXT,
    description TEXT NOT NULL,
    dosage TEXT,
    side_effects TEXT,
    contraindications TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS complications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    disease_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    severity TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS medical_articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    author TEXT,
    source TEXT,
    publication_date TEXT,
    relevance_score REAL DEFAULT 0.0,
    embedded INTEGER DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS disease_symptom (
    disease_id INTEGER NOT NULL,
    symptom_id INTEGER NOT NULL,
    PRIMARY KEY (disease_id, symptom_id),
    FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE,
    FOREIGN KEY (symptom_id) REFERENCES symptoms(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS disease_treatment (
    disease_id INTEGER NOT NULL,
    treatment_id INTEGER NOT NULL,
    PRIMARY KEY (disease_id, treatment_id),
    FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE,
    FOREIGN KEY (treatment_id) REFERENCES treatments(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS disease_medication (
    disease_id INTEGER NOT NULL,
    medication_id INTEGER NOT NULL,
    PRIMARY KEY (disease_id, medication_id),
    FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE,
    FOREIGN KEY (medication_id) REFERENCES medications(id) ON DELETE CASCADE
);
"""

conn = sqlite3.connect(DB_PATH)
try:
    cur = conn.cursor()
    cur.executescript(schema_sql)
    conn.commit()
    print(f"SQLite database initialized at {DB_PATH}")
finally:
    conn.close()

# Touch an empty evaluation_results.json if not present
eval_path = os.path.join(DATA_DIR, 'evaluation_results.json')
if not os.path.exists(eval_path):
    with open(eval_path, 'w') as f:
        f.write('{}')
    print(f"Created placeholder {eval_path}")

print('Init complete.')
