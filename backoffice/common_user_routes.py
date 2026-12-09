from flask import Blueprint, jsonify, request

from backoffice.auth import api_token_required
from database.database import SessionLocal
from database.services.stock_service import StockService

common_user_bp = Blueprint("common_user", __name__)


def _run(action):
    """Run action(db) in a session; map service errors to HTTP responses.

    The branch is NEVER taken from the request - it comes from the
    authenticated user inside StockService.
    """
    db = SessionLocal()
    try:
        body, status = action(db)
        db.commit()
        return jsonify(body), status
    except PermissionError as e:
        db.rollback()
        return jsonify({"message": str(e)}), 403
    except LookupError as e:
        db.rollback()
        return jsonify({"message": str(e)}), 404
    except ValueError as e:
        db.rollback()
        return jsonify({"message": str(e)}), 400
    finally:
        db.close()


@common_user_bp.route("/stock/add", methods=["POST"])
@api_token_required
def add_stock(current_user):
    data = request.get_json(silent=True) or {}

    def action(db):
        stock = StockService.add_stock(
            db, current_user, data.get("product_id"), data.get("amount"))
        return {"message": "Stock added.",
                "product_id": stock.product_id,
                "new_quantity": stock.quantity}, 200
    return _run(action)


@common_user_bp.route("/stock/remove", methods=["POST"])
@api_token_required
def remove_stock(current_user):
    data = request.get_json(silent=True) or {}

    def action(db):
        stock = StockService.remove_stock(
            db, current_user, data.get("product_id"), data.get("amount"))
        return {"message": "Stock removed.",
                "product_id": stock.product_id,
                "new_quantity": stock.quantity}, 200
    return _run(action)


@common_user_bp.route("/stock/list", methods=["GET"])
@api_token_required
def list_branch_stock(current_user):
    def action(db):
        items = StockService.get_branch_stock(db, current_user)
        return [{"stock_id": s.id,
                 "product_id": s.product_id,
                 "quantity": s.quantity} for s in items], 200
    return _run(action)


@common_user_bp.route("/stock/quantity/<product_id>", methods=["GET"])
@api_token_required
def get_quantity(current_user, product_id):
    def action(db):
        quantity = StockService.get_product_quantity(db, current_user, product_id)
        return {"product_id": product_id, "quantity": quantity}, 200
    return _run(action)