from database.models.stock import Stock
from database.services.validation_service import ValidationService


class StockService:
    """All methods scope queries to user.branch_id, so another branch's
    stock can never be read or changed, whatever the client sends."""

    @staticmethod
    def _check_access(user):
        if user is None:
            raise PermissionError("User not found.")
        if user.role != "user":
            raise PermissionError("Only common users can manage stock.")
        if user.branch_id is None:
            raise PermissionError("No branch is assigned to this user.")

    @staticmethod
    def _find(db, user, product_id):
        return (
            db.query(Stock)
            .filter_by(branch_id=user.branch_id, product_id=product_id)
            .first()
        )

    @staticmethod
    def add_stock(db, user, product_id, amount):
        StockService._check_access(user)
        product_id = ValidationService.validate_product_id(product_id)
        ValidationService.validate_quantity(amount)

        stock = StockService._find(db, user, product_id)
        if stock is None:
            stock = Stock(branch_id=user.branch_id,
                          product_id=product_id, quantity=0)
            db.add(stock)
        stock.quantity += amount
        return stock

    @staticmethod
    def remove_stock(db, user, product_id, amount):
        StockService._check_access(user)
        product_id = ValidationService.validate_product_id(product_id)
        ValidationService.validate_quantity(amount)

        stock = StockService._find(db, user, product_id)
        if stock is None:
            raise LookupError("Product not found in your branch.")
        ValidationService.validate_stock_update(stock.quantity, -amount)
        stock.quantity -= amount
        return stock

    @staticmethod
    def get_branch_stock(db, user):
        """Products currently in stock (quantity > 0) for the user's branch."""
        StockService._check_access(user)
        return (
            db.query(Stock)
            .filter(Stock.branch_id == user.branch_id, Stock.quantity > 0)
            .order_by(Stock.product_id)
            .all()
        )

    @staticmethod
    def get_product_quantity(db, user, product_id):
        StockService._check_access(user)
        product_id = ValidationService.validate_product_id(product_id)
        stock = StockService._find(db, user, product_id)
        if stock is None:
            raise LookupError("Product not found in your branch.")
        return stock.quantity