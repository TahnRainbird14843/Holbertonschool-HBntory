from flask import Blueprint, redirect, url_for, render_template, request, make_response
import jwt
from datetime import datetime, timezone, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os
from backoffice.common_user_routes import common_user_bp
from database.database import SessionLocal
from database.models.user import User


template_dir = os.path.abspath('../templates')
backoffice_page = Blueprint('backoffice_page', "HBntory", template_folder=template_dir)
backoffice_page.register_blueprint(common_user_bp)
JWT_SECRET_KEY = 'secret key'



def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.cookies.get('jwt_token')

        if not token:
            return redirect(url_for('backoffice_page.index'))

        try:
            data = jwt.decode(token, JWT_SECRET_KEY, algorithms=['HS256'])
            db = SessionLocal()
            current_user = (
                    db.query(User)
                    .filter_by(username=data["username"]).first()
            )
            if (
                current_user is None
                or current_user.is_deleted
            ):
                return redirect(url_for('backoffice_page.index'))
        except:
            return redirect(url_for('backoffice_page.index'))

        return f(current_user, *args, **kwargs)

    return decorated


@backoffice_page.route('/')
def index():
    return render_template("login.html", error=request.args.get("error"))


@backoffice_page.route('/admin')
@token_required
def admin(current_user):
    if current_user.role != "admin":
        return redirect(url_for('backoffice_page.index'))
    return render_template(
            'admin.html',
            current_user=current_user
    )

@backoffice_page.route('/users')
@token_required
def users(current_user):
    return "Users page"

@backoffice_page.route('/branches')
@token_required
def branches(current_user):
    return "Branches page"


@backoffice_page.route('/common-user')
@token_required
def user(current_user):
    if current_user.role != "user":
        return redirect(url_for('backoffice_page.index'))
    return ("you are logged in as a common user")


@backoffice_page.route('/login', methods=["POST", "GET"])
def login():
    if request.method != "POST":
        return redirect(url_for("backoffice_page.index"))

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    db = SessionLocal()
    try:
        user = db.query(User).filter_by(username=username).first()

<<<<<<< HEAD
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
=======
        db = SessionLocal()

        user = (
                db.query(User)
                .filter_by(
                    username=username
                ).first()
            )

        if user is None:
            return redirect(url_for('backoffice_page.index'))
        if user.is_deleted:
            return redirect(url_for('backoffice_page.index'))
        if user.password_hash == password:
            if user.role == 'admin':
                resp = make_response(redirect(url_for('backoffice_page.admin')))
            else:
                resp = make_response(redirect(url_for('backoffice_page.user')))
            token = jwt.encode(
                {
                    'username':user.username,
                    'role': user.role,
                    'exp': (
                        datetime.now(timezone.utc)
                        +timedelta(minutes=60)
                    )
                },
                JWT_SECRET_KEY,
                algorithm='HS256'
            )
            resp.set_cookie('jwt_token', token)
            return resp
    return redirect(url_for('backoffice_page.index'))
>>>>>>> origin
