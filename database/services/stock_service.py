from sqlalchemy import func
from database.models.stock import Stock
from database.services.validation_service import ValidationService
from database.services.product_service import ProductService


class StockService:
    """Provides a list of functions that are used for the stock.
    A user can only use the stock in their own branch.
    """

    @staticmethod
    def add_stock(user, stock, amount):
        """This adds an amount to the stock.
        Raises an error if the user is missing or is an admin, if the stock is
        missing or in another branch, or if the amount is not valid.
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
        """This removes an amount from the stock.
        Raises the same errors as add_stock, and also if there is not enough
        stock to remove.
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
        """This returns the stock in the user's branch.
        Products with a quantity of 0 are not included.
        Raises an error if the user is missing.
        """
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
        """This returns the quantity of the stock.
        Raises an error if the user is missing or it is in another branch.
        """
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
        """This checks that the user is able to manage stock.
        Raises an error if the user is missing, is an admin or has no branch.
        """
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
        """This finds a product in the user's branch, or None if not found.
        Upper and lower case letters are treated the same.
        """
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

    @staticmethod
    def get_or_create_stock(db, user, product_id):
        """This finds a product in the user's branch.
        If it is not there, it creates it with a quantity of 0.
        Raises an error if the product does not exist in the Product API.
        """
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
        