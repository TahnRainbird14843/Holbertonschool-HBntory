from flask import (Blueprint, request, jsonify)
from database.database_vars import SessionLocal
from database.models.user import User
from database.models.stock import Stock
from database.models.user import User
from database.services.stock_service import StockService

common_user_bp = Blueprint("common_user", __name__)


@common_user_bp.before_request
def check_login():
    # token_required lives in web_api.py, which imports this file,
    # so it is imported here, when a request arrives, to avoid a circular import
    from backoffice.web_api import token_required

    def check_user(current_user):
        # The logged in user can only act as themselves
        if request.method == "POST":
            user_id = (request.get_json(silent=True) or {}).get("user_id")
        else:
            user_id = request.view_args.get("user_id")
        if str(user_id) != str(current_user.id):
            return jsonify({
                "message": "Cannot act as another user."
            }), 403

    return token_required(check_user)()


@common_user_bp.errorhandler(ValueError)
def handle_value_error(e):
    # Errors raised by the services (wrong branch, negative stock, etc.)
    return jsonify({
        "message": str(e)
    }), 400


@common_user_bp.route("/stock/add", methods=["POST"])
def add_stock():
    db = SessionLocal()
    data = request.get_json()
    user = db.query(User).filter_by(id=data["user_id"]).first()
    stock = db.query(Stock).filter_by(id=data["stock_id"]).first()
    StockService.add_stock(
            user,
            stock,
            data["amount"]
    )
    db.commit()

    return jsonify({
        "message": "Stock added.",
        "new_quantity": stock.quantity
    })


@common_user_bp.route("/stock/remove", methods=["POST"])
def remove_stock():
    db = SessionLocal()
    data = request.get_json()
    user = db.query(User).filter_by(id=data["user_id"]).first()
    stock = db.query(Stock).filter_by(id=data["stock_id"]).first()
    StockService.remove_stock(
            user,
            stock,
            data["amount"]
    )
    db.commit()
    return jsonify({
        "message": "Stock removed.",
        "new_quantity": stock.quantity
    })


@common_user_bp.route("/stock/list<int:user_id>", methods=["GET"])
def list_branch_stock(user_id):
    db = SessionLocal()
    user = db.query(User).filter_by(id=user_id).first()
    stock_items = db.query(Stock).all()
    branch_stock = StockService.get_branch_stock(
            user,
            stock_items
    )
    result = []
    for stock in branch_stock:
        result.append({
            "stock_id": stock.id,
            "product_id": stock.product_id,
            "quantity": stock.quantity
        })
    return jsonify(result)


@common_user_bp.route(
        "/stock/quantity/<int:user_id>/<product_id>",
        methods=["GET"]
)
def get_quantity(user_id, product_id):
    db = SessionLocal()
    user = db.query(User).filter_by(id=user_id).first()
    stock = db.query(Stock).filter_by(
            branch_id=user.branch_id,
            product_id=product_id
    ).first()
    if stock is None:
        return jsonify({
            "message": "Product not found."
        }), 404
    quantity = StockService.get_product_quantity(
            user,
            stock
    )
    return jsonify({
        "product_id": product_id,
        "quantity": quantity
    })
        
