import os
import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "caseflow.db"

DB_PATH = Path(
    os.environ.get("CASEFLOW_DB_PATH", str(DEFAULT_DB_PATH))
)
def get_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cases (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                department TEXT NOT NULL,
                status TEXT NOT NULL,
                summary TEXT NOT NULL
            )
        """)

        count = conn.execute(
            "SELECT COUNT(*) FROM cases"
        ).fetchone()[0]

        if count == 0:
            conn.executemany("""
                INSERT INTO cases
                (title, department, status, summary)
                VALUES (?, ?, ?, ?)
            """, [
                (
                    "Operation Blue Lantern",
                    "Cybercrime",
                    "Under Review",
                    "Suspicious login activity reported by a regional office."
                ),
                (
                    "Project Glass Harbor",
                    "Digital Forensics",
                    "Evidence Pending",
                    "A workstation image is awaiting forensic review."
                ),
                (
                    "Case CF-1042",
                    "Internal Audit",
                    "Approval Required",
                    "An evidence-access request needs authorization."
                )
            ])

def list_cases():
    with get_db() as conn:
        return conn.execute(
            "SELECT id, title, department, status, summary "
            "FROM cases ORDER BY id"
        ).fetchall()


def get_case(case_id):
    with get_db() as conn:
        return conn.execute(
            "SELECT id, title, department, status, summary "
            "FROM cases WHERE id = ?",
            (case_id,)
        ).fetchone()
