import os
from pathlib import Path
from functools import wraps
from flask import (
    Flask, render_template, abort, request,
    redirect, url_for, session
)
from app.database import init_db, list_cases, get_case
from app.users import init_users_db, verify_user
from app.manifest import preview_manifest, ManifestError
from app.workflow import (
    init_workflow_db, issue_review_token, accept_approval_token, complete_approval
)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        if session.get("role") != "admin":
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def create_app():
    app = Flask(__name__)

    secret_key = os.environ.get("CASEFLOW_SECRET_KEY")
    if not secret_key:
        key_file = Path(__file__).resolve().parent.parent / "instance" / "secret_key"
        if key_file.is_file():
            secret_key = key_file.read_text().strip()

    if not secret_key:
        raise RuntimeError(
            "Secret key is missing. Run scripts/setup_challenge.py first."
        )

    app.config["SECRET_KEY"] = secret_key
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    init_db()
    init_users_db()
    init_workflow_db()

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            user = verify_user(username, password)

            if user:
                session.clear()
                session["user_id"] = user["id"]
                session["username"] = user["username"]
                session["role"] = user["role"]
                return redirect(url_for("cases"))

            return render_template(
                "login.html",
                error="Invalid username or password."
            ), 401

        return render_template("login.html", error=None)

    @app.route("/logout", methods=["POST"])
    def logout():
        session.clear()
        return redirect(url_for("index"))

    @app.route("/cases")
    @login_required
    def cases():
        return render_template("cases.html", cases=list_cases())

    @app.route("/cases/<int:case_id>")
    @login_required
    def case_detail(case_id):
        case = get_case(case_id)

        if case is None:
            abort(404)

        if case_id == 3 and session.get("role") != "admin":
            abort(403)

        return render_template("case_detail.html", case=case)


    @app.route("/evidence/preview", methods=["GET", "POST"])
    @login_required
    def evidence_preview():
        raw = ""
        result = None
        error = None

        if request.method == "POST":
            raw = request.form.get("manifest", "")
            try:
                result = preview_manifest(raw)
            except ManifestError as exc:
                error = str(exc)

        return render_template(
            "manifest_preview.html",
            raw=raw,
            result=result,
            error=error
        )


    @app.route("/review-token", methods=["GET", "POST"])
    @login_required
    def review_token():
        token = None
        error = None

        if request.method == "POST":
            case_ref = request.form.get("case_ref", "").strip()
            try:
                token = issue_review_token(session["user_id"], case_ref)
            except ValueError as exc:
                error = str(exc)

        return render_template(
            "review_token.html", token=token, error=error
        )

    @app.route("/approval/CF-1042", methods=["GET", "POST"])
    @login_required
    def approval_workflow():
        success = False
        error = None

        if request.method == "POST":
            token = request.form.get("token", "").strip()
            success = accept_approval_token(token, "CF-1042")
            if not success:
                error = "Invalid token for this case."

        return render_template(
            "approval_workflow.html", success=success, error=error
        )


    @app.route("/approval/complete", methods=["POST"])
    @login_required
    def complete_approval_route():
        token = request.form.get("token", "").strip()
        promoted_user_id = complete_approval(token, "CF-1042")

        if not promoted_user_id:
            abort(403)

        if promoted_user_id == session.get("user_id"):
            session["role"] = "admin"

        return redirect(url_for("admin_flag"))

    @app.route("/admin/flag")
    @admin_required
    def admin_flag():
        return render_template(
            "admin_flag.html",
            flag="CASEFLOW{broken_trust_approval_chain}"
        )

    return app
   
