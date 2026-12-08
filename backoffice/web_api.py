from datetime import datetime, timezone, timedelta

import jwt
from flask import (Blueprint, redirect, url_for, render_template,
                   request, make_response)
from werkzeug.security import check_password_hash

from backoffice.auth import admin_page_required, user_page_required
from backoffice.common_user_routes import common_user_bp
from config import JWT_SECRET_KEY
from database.database import SessionLocal
from database.models.user import User

backoffice_page = Blueprint("backoffice_page", "HBntory")
backoffice_page.register_blueprint(common_user_bp)

TOKEN_LIFETIME = timedelta(minutes=60)


@backoffice_page.route("/")
def index():
    return render_template("login.html", error=request.args.get("error"))


@backoffice_page.route("/admin")
@admin_page_required
def admin(db, current_user):
    return redirect(url_for("admin.admin_page"))


@backoffice_page.route("/common-user")
@user_page_required
def user(db, current_user):
    return "you are logged in as a common user"


@backoffice_page.route("/login", methods=["POST", "GET"])
def login():
    if request.method != "POST":
        return redirect(url_for("backoffice_page.index"))

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    db = SessionLocal()
    try:
        user = db.query(User).filter_by(username=username).first()

        # Same response for unknown user, deactivated user and wrong
        # password, so the login form doesn't reveal which usernames exist.
        if (user is None
                or user.is_deleted
                or not check_password_hash(user.password_hash, password)):
            return redirect(url_for("backoffice_page.index", error=1))

        if user.role == "admin":
            target = "admin.admin_page"
        else:
            target = "backoffice_page.user"

        token = jwt.encode(
            {
                "user_id": user.id,
                "username": user.username,
                "role": user.role,
                "exp": datetime.now(timezone.utc) + TOKEN_LIFETIME,
            },
            JWT_SECRET_KEY,
            algorithm="HS256",
        )

        resp = make_response(redirect(url_for(target)))
        resp.set_cookie(
            "jwt_token",
            token,
            httponly=True,
            samesite="Lax",
            max_age=int(TOKEN_LIFETIME.total_seconds()),
        )
        return resp
    finally:
        db.close()


@backoffice_page.route("/logout")
def logout():
    resp = make_response(redirect(url_for("backoffice_page.index")))
    resp.delete_cookie("jwt_token")
    return resp
