# app.py - thin routes only. Security decisions are made in auth.py.
import sqlite3
from datetime import datetime

from flask import Flask, abort, redirect, render_template, request, session, url_for

import auth
import config
from db import query_all, query_one

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
app.config["SESSION_COOKIE_NAME"] = config.SESSION_COOKIE


@app.context_processor
def inject_globals():
    """Every template gets the build name (footer), the current user (nav) and,
    when logged in, that user's full row (sidebar card: display name)."""
    user = auth.current_user()
    me = query_one("SELECT id, username, role, display_name, email FROM users WHERE id = ?",
                   (user["id"],)) if user else None
    return {"build": config.BUILD, "user": user, "me": me}


@app.errorhandler(sqlite3.Error)
def db_error(err):
    """A bad input shows an error page instead of crashing the app."""
    return render_template("error.html", code=500, message="Database error."), 500


@app.errorhandler(404)
def not_found(err):
    return render_template("error.html", code=404, message="Page or user not found."), 404


def start_session(user, via):
    """Remember the logged-in user in the session cookie."""
    session.clear()  # FIX: drop any old session data first (prevents session fixation)
    session["user_id"] = user["id"]
    session["username"] = user["username"]
    session["role"] = user["role"]
    session["login_via"] = via                                   # shown on the dashboard
    session["login_at"] = datetime.now().strftime("%H:%M, %d %b")  # shown on the dashboard


def landing_page(user):
    """Where to go after login: admins open the admin console, everyone else the dashboard.
    Navigation only; /admin still runs auth.can_access_admin() on every request."""
    return url_for("admin") if user["role"] == "admin" else url_for("dashboard")


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        user = auth.verify_login(request.form.get("username", ""), request.form.get("password", ""))
        if user:
            start_session(user, "login")
            return redirect(landing_page(user))
        error = "Invalid username or password."
    return render_template("login.html", error=error)


@app.route("/quick-login", methods=["GET", "POST"])
def quick_login():
    error = None
    if request.method == "POST":
        user = auth.quick_login_user(request.form.get("username", ""), request.form.get("password", ""))
        if user:
            start_session(user, "quick login")
            return redirect(landing_page(user))
        error = "Quick login failed."
    return render_template("quick_login.html", error=error)


@app.route("/dashboard")
@auth.login_required
def dashboard():
    # Display data only: directory counts for the stat tiles.
    stats = query_one("SELECT COUNT(*) AS total, SUM(role = 'admin') AS admins FROM users")
    return render_template("dashboard.html", stats=stats)


@app.route("/admin")
@auth.login_required
def admin():
    if not auth.can_access_admin(auth.current_user(), request.args):
        return render_template("admin.html", allowed=False), 403
    users = query_all("SELECT id, username, role, display_name, email FROM users ORDER BY id")
    return render_template("admin.html", allowed=True, users=users)


@app.route("/profile/<int:profile_id>")
@auth.login_required
def profile(profile_id):
    profile_user = query_one("SELECT * FROM users WHERE id = ?", (profile_id,))
    if profile_user is None:
        abort(404)
    if not auth.can_view_profile(auth.current_user(), profile_id):
        return render_template("profile.html", allowed=False, profile=None), 403
    return render_template("profile.html", allowed=True, profile=profile_user)


@app.route("/search")
def search():
    q = request.args.get("q", "")
    # The query is parameterized; V5 was fixed in search.html (autoescape).
    like = f"%{q}%"
    results = query_all("SELECT id, username, display_name, role, email FROM users "
                        "WHERE display_name LIKE ? OR username LIKE ? ORDER BY display_name",
                        (like, like)) if q else []
    return render_template("search.html", q=q, results=results)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
