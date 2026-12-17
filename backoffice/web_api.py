from flask import Blueprint, redirect, url_for, render_template, request, make_response
import jwt
from datetime import datetime, timezone, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os
from backoffice.common_user_routes import common_user_bp
from database.database_vars import SessionLocal
from database.models.user import User
from database.models.stock import Stock
from database.models.branch import Branch
from database.services.user_service import UserService
from database.services.stock_service import StockService
from database.services.validation_service import ValidationService
from database.services.product_service import ProductService, ProductAPIError


template_dir = os.path.abspath('../templates')
backoffice_page = Blueprint('backoffice_page', "HBntory", template_folder=template_dir)
backoffice_page.register_blueprint(common_user_bp)
JWT_SECRET_KEY = '93Uwi2WpuVFPN2OAY7Wbmm2Q8GGe4vMy'
ADMIN_PASS = generate_password_hash('password')


@backoffice_page.teardown_app_request
def close_db_session(exception=None):
    SessionLocal.remove()



def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.cookies.get('jwt_token')

        if not token:
            print("no token")
            return redirect(url_for('backoffice_page.index'))

        try:
            data = jwt.decode(token, JWT_SECRET_KEY, algorithms=['HS256'])
            db = SessionLocal()
            current_user = (
                    db.query(User)
                    .filter_by(username=data["username"]).first()
            )
            if (
                data["username"] != "admin" and (
                    current_user is None
                    or current_user.is_deleted
                )
            ):
                return redirect(url_for('backoffice_page.index'))
        except:
            return redirect(url_for('backoffice_page.index'))

        if current_user:
            return f(current_user, *args, **kwargs)
        return f({'username': 'admin', 'role': 'admin'}, *args, **kwargs)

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
    if current_user['role'] != "admin":
        print("get lost nerd")
        return redirect(url_for('backoffice_page.index'))
    db = SessionLocal()
    print("hello")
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
    if current_user['role'] != 'admin':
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
    if current_user['role'] != 'admin':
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
    if current_user['role'] != 'admin':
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
    if current_user['role'] != 'admin':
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
    if current_user['role'] != 'admin':
        return redirect(url_for('backoffice_page.index'))
    username = request.form['username']
    password = request.form['password']
    role = request.form['role']
    branch = request.form['branch_id']
    try:
        UserService.create_user(
                username=username,
                password=password,
                role=role,
                branch_id=branch
        )

    except ValueError as e:
        db = SessionLocal()
        users = db.query(User).all()
        branches = db.query(Branch).all()

        return render_template(
                'users.html',
                users=users,
                branches=branches,
                error=str(e)
        )

    return redirect(url_for('backoffice_page.users'))

@backoffice_page.route('/delete-user', methods=['POST'])
@token_required
def delete_user(current_user):
    if current_user['role'] != 'admin':
        return redirect(url_for('backoffice_page.index'))
    user_id = int(request.form['user_id'])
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
    if current_user['role'] != 'admin':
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

@backoffice_page.route('/change-user-branch', methods=['POST'])
@token_required
def change_user_branch(current_user):
    if current_user['role'] != 'admin':
        return redirect(url_for('backoffice_page.index'))
    user_id = int(request.form['user_id'])
    branch_id = int(request.form['branch_id'])
    db = SessionLocal()
    user = (
            db.query(User)
            .filter_by(id=user_id)
            .first()
    )
    UserService.assign_branch(user, branch_id)
    db.commit()
    return redirect(url_for('backoffice_page.users'))

@backoffice_page.route('/change-password', methods=['POST'])
@token_required
def change_password(current_user):
    if current_user['role'] != 'admin':
        return redirect(url_for('backoffice_page.index'))
    user_id = int(request.form['user_id'])
    new_password = request.form['new_password']
    db = SessionLocal()
    try:
        user = (
                db.query(User)
                .filter_by(id=user_id)
                .first()
        )
        UserService.change_password(user, new_password)
        db.commit()
        users = db.query(User).all()
        branches = db.query(Branch).all()
    finally:
        db.close()
    return render_template(
            'users.html',
            users=users,
            branches=branches,
            success='Password updated Successfully'
    )

@backoffice_page.route('/branches')
@token_required
def branches(current_user):
    if current_user['role'] != 'admin':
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
    return render_template(
            'user_dashboard.html',
            current_user=current_user
    )

def render_branch_stock(db, current_user, message=None, error=None,
                        template='branch_stock.html'):
    branch = (
            db.query(Branch)
            .filter_by(id=current_user.branch_id)
            .first()
    )
    stock_items = (
            db.query(Stock)
            .filter_by(branch_id=current_user.branch_id)
            .all()
    )
    stock = StockService.get_branch_stock(
            current_user,
            stock_items
    )
    warning = None
    try:
        catalog = ProductService.get_catalog()
    except ProductAPIError:
        catalog = {}
        warning = "Product names are unavailable right now."
    return render_template(
            template,
            stock=stock,
            branch=branch,
            catalog=catalog,
            current_user=current_user,
            message=message,
            error=error,
            warning=warning
    )


@backoffice_page.route('/branch-stock')
@token_required
def branch_stock(current_user):
    if current_user.role != "user":
        return redirect(url_for('backoffice_page.index'))
    db = SessionLocal()
    try:
        message = None
        updated = request.args.get('updated')
        if updated:
            try:
                stock = StockService.find_stock(
                        db,
                        current_user,
                        updated
                )
            except ValueError:
                stock = None
            if stock is not None:
                message = (
                        f"Stock updated: {stock.product_id} "
                        f"now has {stock.quantity} in stock."
                )
        return render_branch_stock(db, current_user, message=message)
    finally:
        db.close()


@backoffice_page.route('/update-stock')
@token_required
def update_stock(current_user):
    if current_user.role != "user":
        return redirect(url_for('backoffice_page.index'))
    db = SessionLocal()
    try:
        message = None
        updated = request.args.get('updated')
        if updated:
            try:
                stock = StockService.find_stock(
                        db,
                        current_user,
                        updated
                )
            except ValueError:
                stock = None
            if stock is not None:
                message = (
                        f"Stock updated: {stock.product_id} "
                        f"now has {stock.quantity} in stock."
                )
        return render_branch_stock(
                db, current_user,
                message=message,
                template='update_stock.html'
        )
    finally:
        db.close()


@backoffice_page.route('/add-stock', methods=['GET', 'POST'])
@token_required
def add_stock(current_user):
    if current_user.role != "user":
        return redirect(url_for('backoffice_page.index'))
    db = SessionLocal()
    try:
        if request.method == 'GET':
            return redirect(url_for('backoffice_page.update_stock'))
        template = 'update_stock.html'
        try:
            amount = ValidationService.parse_quantity(
                    request.form['amount']
            )
            stock = StockService.get_or_create_stock(
                    db,
                    current_user,
                    request.form['product_id']
            )
            StockService.add_stock(
                    current_user,
                    stock,
                    amount
            )
            db.commit()
        except ProductAPIError as e:
            db.rollback()
            return render_branch_stock(
                    db, current_user,
                    error=str(e),
                    template=template
            ), 503
        except ValueError as e:
            db.rollback()
            return render_branch_stock(
                    db, current_user,
                    error=str(e),
                    template=template
            ), 400
        return redirect(url_for(
                'backoffice_page.update_stock',
                updated=stock.product_id
        ))
    finally:
        db.close()


@backoffice_page.route('/remove-stock', methods=['POST'])
@token_required
def remove_stock(current_user):
    if current_user.role != "user":
        return redirect(url_for('backoffice_page.index'))
    db = SessionLocal()
    try:
        try:
            amount = ValidationService.parse_quantity(
                    request.form['amount']
            )
            stock = StockService.find_stock(
                    db,
                    current_user,
                    request.form['product_id']
            )
            if stock is None:
                db.rollback()
                return render_branch_stock(
                        db, current_user,
                        error="Product not found in your branch.",
                        template='update_stock.html'
                ), 404
            StockService.remove_stock(
                    current_user,
                    stock,
                    amount
            )
            db.commit()
        except ValueError as e:
            db.rollback()
            return render_branch_stock(
                    db, current_user,
                    error=str(e),
                    template='update_stock.html'
            ), 400
        return redirect(url_for(
                'backoffice_page.update_stock',
                updated=stock.product_id
        ))
    finally:
        db.close()


@backoffice_page.route('/stock-quantity')
@token_required
def stock_quantity(current_user):
    if current_user.role != "user":
        return redirect(url_for('backoffice_page.index'))
    db = SessionLocal()
    try:
        product_id = request.args.get('product_id', '').strip()
        try:
            stock = StockService.find_stock(
                    db,
                    current_user,
                    product_id
            )
            if stock is None:
                return render_branch_stock(
                        db, current_user,
                        message=f"Product {product_id} has no stock in this branch."
                )
            quantity = StockService.get_product_quantity(
                    current_user,
                    stock
            )
        except ValueError as e:
            return render_branch_stock(
                    db, current_user,
                    error=str(e)
            ), 400
        return render_branch_stock(
                db, current_user,
                message=f"Product {stock.product_id}: {quantity} in stock."
        )
    finally:
        db.close()


@backoffice_page.route('/login', methods=["POST", "GET"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == 'admin' and check_password_hash(ADMIN_PASS, password):
            resp = make_response(redirect(url_for('backoffice_page.admin')))
            token = jwt.encode(
                {
                    'username': 'admin',
                    'role': 'admin',
                    'exp': (
                        datetime.now(timezone.utc)
                        +timedelta(minutes=60)
                    )
                },
                JWT_SECRET_KEY,
                algorithm='HS256'
            )
        else:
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
            if check_password_hash(user.password_hash, password):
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
        resp.set_cookie(
            'jwt_token',
            token,
            httponly=True, # JS cannot read this cookie
            samesite='Lax' # blocks cross-site POST CSRF
            )
        return resp
    return redirect(url_for('backoffice_page.index'))
