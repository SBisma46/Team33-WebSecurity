# auth.py - ALL security decisions for the portal live in this file.
# Compare with vulnerable_app/auth.py: each "# VULN" became a "# FIX".
from functools import wraps

from flask import redirect, session, url_for
from werkzeug.security import check_password_hash

from db import query_one


def verify_login(username, password):
    """Return the user row if username + password match, else None."""
    # FIX V1: parameterized query. The "?" placeholder sends the username as
    # data, so "alisha' --" is just a strange username, never SQL code.
    user = query_one("SELECT * FROM users WHERE username = ?", (username,))
    # FIX V1: compare against the stored hash (constant-time check).
    if user and check_password_hash(user["password"], password):
        return user
    return None


def quick_login_user(username, password):
    """'Quick login' form: same rules as normal login."""
    # FIX V2: reuse verify_login, so the password is always checked.
    return verify_login(username, password)


def get_role_from_db(user_id):
    """Look the role up in the database, never trust the client."""
    row = query_one("SELECT role FROM users WHERE id = ?", (user_id,))
    return row["role"] if row else None


def can_access_admin(user, args):
    """Decide whether this user may open /admin."""
    # FIX V3: role is loaded from the DB by session user id; URL args are ignored.
    return get_role_from_db(user["id"]) == "admin"


def can_view_profile(user, profile_id):
    """Decide whether this user may view /profile/<profile_id>."""
    # FIX V4: only the owner, or a genuine admin (role from the DB), may view it.
    return user["id"] == profile_id or get_role_from_db(user["id"]) == "admin"


def current_user():
    """The logged-in user from the session, or None."""
    if "user_id" not in session:
        return None
    return {
        "id": session["user_id"],
        "username": session["username"],
        "role": session["role"],  # display only; permission checks use the DB
    }


def login_required(view):
    """Decorator: send anonymous visitors to /login."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if current_user() is None:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper
