# auth.py - ALL security decisions for the portal live in this file.
# The fixed build differs from this one almost only here.
from functools import wraps

from flask import redirect, session, url_for

from db import query_one


def verify_login(username, password):
    """Return the user row if username + password match, else None."""
    # VULN V1: user input is pasted straight into the SQL string.
    # username "alisha' --" turns the rest of the query into a comment,
    # so the password check disappears (SQL injection).
    sql = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    return query_one(sql)


def quick_login_user(username, password):
    """'Quick login' form: should check the password like normal login."""
    # VULN V2: only checks that the username exists; the password is ignored
    # (broken authentication / authentication bypass).
    return query_one("SELECT * FROM users WHERE username = ?", (username,))


def can_access_admin(user, args):
    """Decide whether this user may open /admin."""
    # VULN V3: trusts a client-controlled value. ?role=admin in the URL
    # makes any logged-in user an admin (privilege escalation).
    return user["role"] == "admin" or args.get("role") == "admin"


def can_view_profile(user, profile_id):
    """Decide whether this user may view /profile/<profile_id>."""
    # VULN V4: no ownership check, any logged-in user can read any profile
    # by changing the number in the URL (IDOR).
    return True


def current_user():
    """The logged-in user from the session, or None."""
    if "user_id" not in session:
        return None
    # VULN (part of V3): role comes from the session as set at login,
    # not re-checked against the database.
    return {
        "id": session["user_id"],
        "username": session["username"],
        "role": session["role"],
    }


def login_required(view):
    """Decorator: send anonymous visitors to /login."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if current_user() is None:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper
