from flask import (Blueprint, request, jsonify)
from database.database import SessionLocal
from database.models.user import User
from database.models.stock import Stock
from database.models.user import User
from database.services.stock_service import StockService
from backoffice.auth import api_token_required

common_user_bp = Blueprint("common_user", __name__)


@common_user_bp.route("/stock/add", methods=["POST"])
@api_token_required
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
@api_token_required
def remove_stock():
    db = SessionLocal()
    data = request.get_json()
    user = db.query(User).filter_by(id=data["user_id"]).first()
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
@api_token_required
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
@api_token_required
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
        
