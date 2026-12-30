import unittest

from app import create_app
from app.manifest import preview_manifest, ManifestError


class CaseFlowTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import sqlite3
        from app.database import DB_PATH
        from app.users import create_user

        cls.app = create_app()
        cls.app.config["TESTING"] = True
        cls.client = cls.app.test_client()

        # Create isolated test accounts if they do not already exist.
        with sqlite3.connect(DB_PATH) as conn:
            existing = {
                row[0] for row in
                conn.execute("SELECT username FROM users").fetchall()
            }

        if "analyst_test" not in existing:
            create_user("analyst_test", "TestAnalyst-2026!", "analyst")

        if "admin_test" not in existing:
            create_user("admin_test", "TestAdmin-2026!", "admin")

    def setUp(self):
        import sqlite3
        from app.database import DB_PATH

        self.client.post("/logout")

        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "UPDATE users SET role = 'analyst' WHERE username = ?",
                ("analyst_test",),
            )
            conn.execute(
                "UPDATE users SET role = 'admin' WHERE username = ?",
                ("admin_test",),
            )
            conn.execute("DELETE FROM review_tokens")

    def login(self, username, password):
        return self.client.post(
            "/login",
            data={"username": username, "password": password},
            follow_redirects=False,
        )

    def test_login_page_loads(self):
        response = self.client.get("/login")
        self.assertEqual(response.status_code, 200)

    def test_cases_require_login(self):
        response = self.client.get("/cases")
        self.assertIn(response.status_code, (302, 401))

    def test_analyst_cannot_access_restricted_case(self):
        response = self.login("analyst_test", "TestAnalyst-2026!")
        self.assertEqual(response.status_code, 302)

        response = self.client.get("/cases/3")
        self.assertEqual(response.status_code, 403)

    def test_admin_can_access_restricted_case(self):
        response = self.login("admin_test", "TestAdmin-2026!")
        self.assertEqual(response.status_code, 302)

        response = self.client.get("/cases/3")
        self.assertEqual(response.status_code, 200)

    def test_flag_requires_admin_session(self):
        response = self.client.get("/admin/flag")
        self.assertIn(response.status_code, (302, 401))

    def test_normal_manifest_is_accepted(self):
        manifest = """
        {
          "case_ref": "CF-1042",
          "classification": "public",
          "purpose": "routine-review"
        }
        """
        result = preview_manifest(manifest)
        self.assertEqual(result["status"], "Preview accepted")
        self.assertIn("No additional workflow metadata", result["message"])

    def test_invalid_manifest_purpose_is_rejected(self):
        manifest = """
        {
          "case_ref": "CF-1042",
          "classification": "public",
          "purpose": "unknown"
        }
        """
        with self.assertRaises(ManifestError):
            preview_manifest(manifest)

    def test_parser_differential_reveals_workflow_clue(self):
        manifest = """
        {
          "case_ref": "CF-1042",
          "classification": "public",
          "classification": "restricted",
          "purpose": "routine-review"
        }
        """
        result = preview_manifest(manifest)
        self.assertIn("approval_queue=CF-1042", result["message"])
        self.assertIn("workflow=review-token", result["message"])
    def test_review_token_is_generated(self):
        self.login("analyst_test", "TestAnalyst-2026!")

        response = self.client.post(
            "/review-token",
            data={"case_ref": "CF-1042"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"case-review", response.data)

    def test_invalid_review_token_is_rejected(self):
        self.login("analyst_test", "TestAnalyst-2026!")

        response = self.client.post(
            "/approval/CF-1042",
            data={"token": "not-a-real-token"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Invalid token for this case.", response.data)

    def test_approval_chain_reaches_flag(self):
        import re
        import sqlite3
        from app.database import DB_PATH

        self.login("analyst_test", "TestAnalyst-2026!")

        response = self.client.post(
            "/review-token",
            data={"case_ref": "CF-1042"},
        )
        self.assertEqual(response.status_code, 200)

        match = re.search(
            rb"<strong>Token:</strong>\s*<code>([^<]+)</code>",
            response.data,
        )
        self.assertIsNotNone(match, "Review token was not found in the page")
        token = match.group(1).decode()

        with sqlite3.connect(DB_PATH) as conn:
            row = conn.execute(
                "SELECT scope FROM review_tokens WHERE token = ?",
                (token,),
            ).fetchone()

        self.assertIsNotNone(row)
        self.assertEqual(row[0], "case-review")

        response = self.client.post(
            "/approval/CF-1042",
            data={"token": token},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Token accepted", response.data)

        response = self.client.post(
            "/approval/complete",
            data={"token": token},
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/flag", response.headers["Location"])

        response = self.client.get("/admin/flag")
        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b"CASEFLOW{broken_trust_approval_chain}",
            response.data,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
