from flask import Blueprint, redirect, url_for, render_template, request, make_response
import jwt
from datetime import datetime, timezone, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os
from backoffice.common_user_routes import common_user_bp
from database.database import SessionLocal
from database.models.user import User
from database.models.stock import Stock
from database.models.branch import Branch
from database.services.user_service import UserService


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
    return render_template("main.html")

@backoffice_page.route('/login-page')
def login_page():
    return render_template('login.html')


@backoffice_page.route('/admin')
@token_required
def admin(current_user):
    if current_user.role != "admin":
        return redirect(url_for('backoffice_page.index'))
    db = SessionLocal()
    try:
        users = db.query(User).all()
        branches = db.query(Branch).all()

        return render_template(
                'admin.html',
                current_user=current_user,
                users=users,
                branches=branches
        )
    finally:
        db.close()

@backoffice_page.route('/logout')
def logout():
    resp = make_response(
            redirect(url_for('backoffice_page.index'))
    )
    resp.set_cookie(
            'jwt_token',
            '',
            expires=0
    )
    return resp

@backoffice_page.route('/users')
@token_required
def users(current_user):
    if current_user.role != 'admin':
        return redirect(url_for('backoffice_page.index'))
    db = SessionLocal()
    try:
        users = db.query(User).all()
        branches = db.query(Branch).all()
        return render_template(
                'users.html',
                users=users,
                branches=branches
        )
    finally:
        db.close()

@backoffice_page.route('/add-branch', methods=['POST'])
@token_required
def add_branch(current_user):
    if current_user.role != 'admin':
        return redirect(url_for('backoffice_page.index'))
    branch_name = request.form['branch_name']
    db = SessionLocal()
    try:
        branch = Branch(name=branch_name)
        db.add(branch)
        db.commit()
        return redirect(url_for('backoffice_page.branches'))
    finally:
        db.close()

@backoffice_page.route('/branch/<int:branch_id>')
@token_required
def branch_details(current_user, branch_id):
    if current_user.role != 'admin':
        return redirect(url_for('backoffice_page.index'))
    db = SessionLocal()
    try:
        branch = (
                db.query(Branch)
                .filter_by(id=branch_id)
                .first()
        )
        users = (
                db.query(User)
                .filter_by(id=branch_id)
                .all()
        )
        return render_template(
                'branch_details.html',
                branch=branch,
                users=users
        )
    finally:
        db.close()

@backoffice_page.route('/delete-branch', methods=['POST'])
@token_required
def delete_branch(current_user):
    if current_user.role != 'admin':
        return redirect(url_for('backoffice_page.index'))
    branch_id = int(request.form['branch_id'])
    db = SessionLocal()
    try:
        branch = (
                db.query(Branch)
                .filter_by(id=branch_id)
                .first()
        )
        if branch:
            db.delete(branch)
            db.commit()

        return redirect(url_for('backoffice_page.branches'))
    finally:
        db.close()
            
@backoffice_page.route('/add-user', methods=['POST'])
@token_required
def add_user(current_user):
    if current_user.role != 'admin':
        return redirect(url_for('backoffice_page.index'))
    username = request.form['username']
    password = request.form['password']
    role = request.form['role']
    UserService.create_user(
            username=username,
            password=password,
            role=role
    )
    return redirect(url_for('backoffice_page.users'))

@backoffice_page.route('/delete-user', methods=['POST'])
@token_required
def delete_user(current_user):
    if current_user.role != 'admin':
        return redirect(url_for('backoffice_page.index'))
    user_id = int(request.form['user_id'])
    # Prevent admin self delete
    if user_id == current_user.id:
        return redirect(url_for('backoffice_page.users'))
    db = SessionLocal()
    try:
        user = db.query(User).filter_by(id=user_id).first()
        UserService.soft_delete_user(user)
        db.commit()
        return redirect(url_for('backoffice_page.users'))
    finally:
        db.close()

@backoffice_page.route('/restore-user', methods=['POST'])
@token_required
def restore_user(current_user):
    if current_user.role != 'admin':
        return redirect(url_for('backoffice_page.index'))
    user_id = int(request.form['user_id'])
    db = SessionLocal()
    try:
        user = db.query(User).filter_by(id=user_id).first()
        UserService.restore_user(user)
        db.commit()
        return redirect(url_for('backoffice_page.users'))
    finally:
        db.close()

@backoffice_page.route('/branches')
@token_required
def branches(current_user):
    if current_user.role != 'admin':
        return redirect(url_for('backoffice_page.index'))
    db = SessionLocal()
    try:
        branches = db.query(Branch).all()
        return render_template(
                'branches.html',
                branches=branches
        )
    finally:
        db.close()


@backoffice_page.route('/common-user')
@token_required
def user(current_user):
    if current_user.role != "user":
        return redirect(url_for('backoffice_page.index'))
    db = SessionLocal()
    stock = (
            db.query(Stock)
            .filter_by(branch_id=current_user.branch_id)
            .all()
    )
    return render_template(
            'user_dashboard.html',
            current_user=current_user,
            stock=stock
    )

@backoffice_page.route('/branch-stock')
@token_required
def branch_stock(current_user):
    db = SessionLocal()
    try:
        stock = (
                db.query(Stock)
                .filter_by(branch_id=current_user.branch_is)
                .all()
        )
        return render_template(
                'branch_stock.html',
                stock=stock,
                current_user=current_user
        )
    finally:
        db.close()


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