
import sqlite3
import os

DB_PATH = os.path.join(
    "data",
    "database",
    "aegis.db"
)


def get_connection():

    os.makedirs(
        os.path.dirname(DB_PATH),
        exist_ok=True
    )

    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = sqlite3.Row

    return connection


def create_tables():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS documents (
        document_id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT,
        document_type TEXT,
        trust_level TEXT,
        revision TEXT,
        effective_date TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS entities (
        entity_id INTEGER PRIMARY KEY AUTOINCREMENT,
        canonical_id TEXT UNIQUE,
        entity_type TEXT,
        description TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS aliases (
        alias_id INTEGER PRIMARY KEY AUTOINCREMENT,
        entity_id INTEGER,
        alias TEXT,
        evidence TEXT,
        decision_status TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS facts (
        fact_id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject TEXT,
        predicate TEXT,
        value TEXT,
        unit TEXT,
        conditions TEXT,
        revision TEXT,
        confidence REAL,
        verification_status TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS evidence (
        evidence_id INTEGER PRIMARY KEY AUTOINCREMENT,
        fact_id INTEGER,
        document_id INTEGER,
        page TEXT,
        section TEXT,
        excerpt TEXT,
        extraction_method TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS conflicts (
        conflict_id INTEGER PRIMARY KEY AUTOINCREMENT,
        fact_id_1 INTEGER,
        fact_id_2 INTEGER,
        conflict_type TEXT,
        resolution_status TEXT,
        explanation TEXT
    )
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_facts_subject
    ON facts(subject)
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_evidence_fact
    ON evidence(fact_id)
    """)

    connection.commit()

    connection.close()


if __name__ == "__main__":

    create_tables()

    print("Database created successfully!")
