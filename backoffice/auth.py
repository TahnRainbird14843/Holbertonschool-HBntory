from functools import wraps

import jwt
from flask import jsonify, redirect, request, url_for

from config import JWT_SECRET_KEY
from database.database import SessionLocal
from database.models.user import User


def _load_user(db):
    """Return the active user for the JWT cookie, or None."""
    token = request.cookies.get("jwt_token")
    if not token:
        return None
    try:
        data = jwt.decode(token, JWT_SECRET_KEY, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        return None
    # Checked against the database on every request, so a user who is
    # deactivated mid-session is locked out immediately.
    return db.query(User).filter_by(
        id=data.get("user_id"),
        is_deleted=False
    ).first()


def _deny(api, status, message):
    if api:
        return jsonify({"error": message}), status
    return redirect(url_for("backoffice_page.index"))


def _require(role, api):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            db = SessionLocal()
            try:
                user = _load_user(db)
                if user is None:
                    return _deny(api, 401, "Authentication required")
                if user.role != role:
                    return _deny(api, 403, f"{role.capitalize()} access required")
                return func(db, user, *args, **kwargs)
            finally:
                db.close()
        return wrapper
    return decorator


# JSON API routes: respond with 401 / 403 and a JSON error.
admin_required = _require("admin", api=True)
user_required = _require("user", api=True)

# Page routes: redirect to the login page instead.
admin_page_required = _require("admin", api=False)
user_page_required = _require("user", api=False)
