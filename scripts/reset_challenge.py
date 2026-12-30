import sqlite3
from pathlib import Path
from app.database import DB_PATH


def reset_challenge():
    project_dir = Path(__file__).resolve().parent.parent
    config_file = project_dir / "instance" / "challenge_user"

    username = "analyst1"
    if config_file.is_file():
        configured_username = config_file.read_text().strip()
        if configured_username:
            username = configured_username

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "UPDATE users SET role = 'analyst' WHERE username = ?",
            (username,),
        )
        conn.execute("DELETE FROM users WHERE username = 'admin1'")
        conn.execute("DELETE FROM review_tokens")

        users = conn.execute(
            "SELECT username, role FROM users ORDER BY username"
        ).fetchall()

    print("CaseFlow challenge reset complete.")
    print("Review tokens cleared.")
    print(f"Reset analyst role for: {username}")
    print("Known development admin account removed.")

    for user, role in users:
        print(f"  {user}: {role}")


if __name__ == "__main__":
    reset_challenge()
