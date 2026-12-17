from sqlalchemy import func
from database.models.stock import Stock
from database.services.validation_service import ValidationService
from database.services.product_service import ProductService


class StockService:

    @staticmethod
    def add_stock(user, stock, amount):
        """Increase the stock by the amount selected and then return the new value.

        Error returned if there is a USER missing, stock is missing or in a different branch,
        or the amount selected is not valid
        """
        if user is None:
            raise ValueError(
                    "User not found."
            )
        if user.role != "user":
            raise ValueError(
                    "Admin users cannot manage stock."
            )
        if stock is None:
            raise ValueError(
                    "Product not found."
            )
        if user.branch_id != stock.branch_id:
            raise ValueError(
                    "Cannot access another branch."
            )

        ValidationService.validate_quantity(amount)
        stock.quantity += amount
        return stock


    @staticmethod
    def remove_stock(user, stock, amount):
        """Decrease the stock by the amount selected and then return the new value.

        Error returned if there is a USER missing, stock is missing or in a different branch,
        or the amount selected is not valid or if it became a negitive
        """
        if user is None:
            raise ValueError(
                    "User not found."
            )
        if user.role != "user":
            raise ValueError(
                    "Admin users cannot manage stock."
            )
        if stock is None:
            raise ValueError(
                    "Product not found."
            )
        if user.branch_id != stock.branch_id:
            raise ValueError(
                    "Cannot access another branch."
            )

        ValidationService.validate_quantity(amount)
        ValidationService.validate_stock_update(
                stock.quantity,
                -amount
        ) 
        stock.quantity -= amount
        return stock

    @staticmethod
    def get_branch_stock(user, stock_items):
        if user is None:
            raise ValueError(
                    "User not found."
            )
        return [
                stock
                for stock in stock_items
                if stock.branch_id == user.branch_id
                and stock.quantity > 0
        ]

    @staticmethod
    def get_product_quantity(user, stock):
        if user is None:
            raise ValueError(
                    "user not found."
            )
        if user.branch_id != stock.branch_id:
            raise ValueError(
                    "Cannot access another branch."
            )

        return stock.quantity


    @staticmethod
    def check_user_branch(user):
        if user is None:
            raise ValueError(
                    "User not found."
            )
        if user.role != "user":
            raise ValueError(
                    "Admin users cannot manage stock."
            )
        if user.branch_id is None:
            raise ValueError(
                    "User is not assigned to a branch."
            )

    @staticmethod
    def find_stock(db, user, product_id):
        # Always searches the user's own branch only
        StockService.check_user_branch(user)
        ValidationService.validate_product_id(product_id)
        return (
                db.query(Stock)
                .filter(
                    Stock.branch_id == user.branch_id,
                    func.lower(Stock.product_id)
                    == str(product_id).strip().lower()
                )
                .first()
        )
# create_stock
# Finds the product from the external Products API in ProductService.get_product(product_id)
# 
    @staticmethod
    def get_or_create_stock(db, user, product_id):
        StockService.check_user_branch(user)
        product = ProductService.get_product(product_id)
        stock = StockService.find_stock(
                db,
                user,
                product["sku"]
        )
        if stock is None:
            stock = Stock(
                    branch_id=user.branch_id,
                    product_id=product["sku"],
                    quantity=0
            )
            db.add(stock)
        return stock
