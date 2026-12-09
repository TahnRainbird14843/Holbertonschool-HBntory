"""Shared JWT auth helpers (kept out of web_api.py to avoid a circular import)."""
from functools import wraps

import jwt
from flask import jsonify, redirect, request, url_for

from config import JWT_SECRET_KEY
from database.database import SessionLocal
from database.models.user import User


def _load_current_user():
    token = request.cookies.get("jwt_token")
    if not token:
        return None
    try:
        data = jwt.decode(token, JWT_SECRET_KEY, algorithms=["HS256"])
        username = data["username"]
    except (jwt.InvalidTokenError, KeyError):
        return None

    db = SessionLocal()
    try:
        user = db.query(User).filter_by(username=username).first()
        if user is None or user.is_deleted:
            return None
        db.expunge(user)  # keep loaded attributes usable after the session closes
        return user
    finally:
        db.close()


def token_required(f):
    """For HTML pages: redirects to the login page when not authenticated."""
    @wraps(f)
    def decorated(*args, **kwargs):
        user = _load_current_user()
        if user is None:
            return redirect(url_for("backoffice_page.index"))
        return f(user, *args, **kwargs)
    return decorated


def api_token_required(f):
    """For JSON endpoints: returns 401 instead of redirecting."""
    @wraps(f)
    def decorated(*args, **kwargs):
        user = _load_current_user()
        if user is None:
            return jsonify({"message": "Authentication required."}), 401
        return f(user, *args, **kwargs)
    return decorated
