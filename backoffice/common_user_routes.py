from flask import (Blueprint, request, jsonify)
import jwt
from database.database import SessionLocal
from database.models.user import User
from database.models.stock import Stock
from database.services.stock_service import StockService

common_user_bp = Blueprint("common_user", __name__)


def get_common_user(db, user_id):
    
    from backoffice.web_api import JWT_SECRET_KEY

    token = request.cookies.get('jwt_token')
    if not token:
        raise PermissionError("Please log in.")
    try:
        data = jwt.decode(token, JWT_SECRET_KEY, algorithms=['HS256'])
    except jwt.InvalidTokenError:
        raise PermissionError("Please log in.")

    user = db.query(User).filter_by(username=data["username"]).first()
    if user is None or user.is_deleted:
        raise PermissionError("Please log in.")
    if user_id != user.id:
        raise PermissionError("Cannot act as another user.")
    if user.role != "user":
        raise PermissionError("Admin users cannot manage stock.")
    if user.branch_id is None:
        raise PermissionError("User is not assigned to a branch.")
    return user


def error_response(db, error, status):
    db.rollback()
    return jsonify({"message": str(error)}), status


@common_user_bp.route("/stock/add", methods=["POST"])
def add_stock():
    db = SessionLocal()
    data = request.get_json(silent=True) or {}
    try:
        user = get_common_user(db, data.get("user_id"))
        stock = db.query(Stock).filter_by(id=data.get("stock_id")).first()
        if stock is None:
            return jsonify({"message": "Stock not found."}), 404
        StockService.add_stock(
                user,
                stock,
                data.get("amount")
        )
        db.commit()

        return jsonify({
            "message": "Stock added.",
            "new_quantity": stock.quantity
        })
    except PermissionError as error:
        return error_response(db, error, 403)
    except ValueError as error:
        return error_response(db, error, 400)
    finally:
        db.close()


@common_user_bp.route("/stock/remove", methods=["POST"])
def remove_stock():
    db = SessionLocal()
    data = request.get_json(silent=True) or {}
    try:
        user = get_common_user(db, data.get("user_id"))
        stock = db.query(Stock).filter_by(id=data.get("stock_id")).first()
        if stock is None:
            return jsonify({"message": "Stock not found."}), 404
        StockService.remove_stock(
                user,
                stock,
                data.get("amount")
        )
        db.commit()
        return jsonify({
            "message": "Stock removed.",
            "new_quantity": stock.quantity
        })
    except PermissionError as error:
        return error_response(db, error, 403)
    except ValueError as error:
        return error_response(db, error, 400)
    finally:
        db.close()


@common_user_bp.route("/stock/list/<int:user_id>", methods=["GET"])
def list_branch_stock(user_id):
    db = SessionLocal()
    try:
        user = get_common_user(db, user_id)
        stock_items = (
                db.query(Stock)
                .filter_by(branch_id=user.branch_id)
                .all()
        )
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
    except PermissionError as error:
        return error_response(db, error, 403)
    except ValueError as error:
        return error_response(db, error, 400)
    finally:
        db.close()


@common_user_bp.route(
        "/stock/quantity/<int:user_id>/<product_id>",
        methods=["GET"]
)
def get_quantity(user_id, product_id):
    db = SessionLocal()
    try:
        user = get_common_user(db, user_id)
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
    except PermissionError as error:
        return error_response(db, error, 403)
    except ValueError as error:
        return error_response(db, error, 400)
    finally:
        db.close()