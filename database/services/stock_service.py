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
        """Filters the stock_items to the USER's branch.
        it doesn't record empty rows.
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
        """Return the stock row's quantity if it is in the user's branch.
        error is raised when USER is missing or stock is in a different branch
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
        """Raise ValueError unless this is a common user with a branch."""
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
        """Return the user's branch stock row for a product, or None.

        Always searches the user's own branch
        """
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
        """This finds the total amount of the branch stock for the selected product.

        the product is selected from the list in the Product API, and a New row will start at 0.

        Error raised when the product is unkown and the Product API is unavailable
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
