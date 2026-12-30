import secrets
import sqlite3

from app.database import DB_PATH


def init_workflow_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS review_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                token TEXT UNIQUE NOT NULL,
                user_id INTEGER NOT NULL,
                case_ref TEXT NOT NULL,
                scope TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


def issue_review_token(user_id, case_ref):
    if case_ref != "CF-1042":
        raise ValueError("No review-token workflow exists for this case.")

    token = secrets.token_urlsafe(18)

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO review_tokens (token, user_id, case_ref, scope)
            VALUES (?, ?, ?, ?)
            """,
            (token, user_id, case_ref, "case-review")
        )

    return token


def accept_approval_token(token, case_ref):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            """
            SELECT token, user_id, case_ref, scope
            FROM review_tokens
            WHERE token = ? AND case_ref = ?
            """,
            (token, case_ref)
        ).fetchone()

    if row is None:
        return False

    # Intentional CTF flaw:
    # The approval workflow checks token existence and case reference,
    # but fails to enforce the token's intended action scope.
    return True


def complete_approval(token, case_ref):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        row = conn.execute(
            """
            SELECT user_id, case_ref, scope
            FROM review_tokens
            WHERE token = ? AND case_ref = ?
            """,
            (token, case_ref)
        ).fetchone()

        if row is None:
            return False

        # Intentional local-CTF flaw:
        # The workflow promotes the token owner without validating
        # whether that identity is authorized to approve this action.
        conn.execute(
            "UPDATE users SET role = 'admin' WHERE id = ?",
            (row["user_id"],)
        )

        return row["user_id"]
