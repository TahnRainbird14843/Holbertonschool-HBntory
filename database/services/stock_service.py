from database.services.validation_service import ValidationService


class StockService:

    @staticmethod
    def add_stock(user, stock, amount):
        if user is None:
            raise ValueError(
                    "User not found."
            )
        if user.role != "user":
            raise ValueError(
                    "Admin users cannot manage stock."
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
        if user is None:
            raise ValueError(
                    "User not found."
            )
        if user.role != "user":
            raise ValueError(
                    "Admin users cannot manage stock."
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