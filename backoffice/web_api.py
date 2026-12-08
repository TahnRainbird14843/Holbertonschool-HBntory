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
    return render_template("login.html")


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

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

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
