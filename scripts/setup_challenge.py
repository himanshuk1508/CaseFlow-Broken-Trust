import getpass
import secrets
import os
from pathlib import Path
import sqlite3

from app import create_app
from app.database import DB_PATH
from app.users import create_user


def setup_challenge():
    username = input("Create analyst username [analyst1]: ").strip()
    if not username:
        username = "analyst1"

    if username == "admin1":
        raise SystemExit("That username is reserved. Choose another.")

    password = getpass.getpass("Set analyst password: ")
    confirm = getpass.getpass("Confirm analyst password: ")

    if len(password) < 12:
        raise SystemExit("Use a password with at least 12 characters.")

    if password != confirm:
        raise SystemExit("Passwords do not match.")

    # Persist a stable, private Flask secret key for future restarts.
    key_file = Path(__file__).resolve().parent.parent / "instance" / "secret_key"
    key_file.parent.mkdir(parents=True, exist_ok=True)
    key_file.parent.chmod(0o700)

    if not os.environ.get("CASEFLOW_SECRET_KEY") and not key_file.exists():
        key_file.write_text(secrets.token_hex(32))
        key_file.chmod(0o600)

    # Initialize application tables without starting the web server.
    create_app()

    with sqlite3.connect(DB_PATH) as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,),
        ).fetchone()

    if existing:
        raise SystemExit(
            f"User {username!r} already exists. "
            "Choose another username or reset the existing installation."
        )

    create_user(username, password, role="analyst")

    # Store the configured challenge account locally, outside Git.
    config_file = Path(__file__).resolve().parent.parent / "instance" / "challenge_user"
    config_file.write_text(username + chr(10))
    config_file.chmod(0o600)

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "DELETE FROM review_tokens"
        )
        conn.execute(
            "DELETE FROM users WHERE username = 'admin1'"
        )

    print("\nCaseFlow setup complete.")
    print(f"Database: {DB_PATH}")
    print(f"Analyst account created: {username}")
    print("No admin account was created.")
    print("Keep the analyst password safe for the challenge.")


if __name__ == "__main__":
    setup_challenge()
