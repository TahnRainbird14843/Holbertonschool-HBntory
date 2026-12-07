from services.validation_service import ValidationService


class StockService:

    @staticmethod
    def add_stock(stock, amount):

        ValidationService.validate_quantity(amount)
        stock.quantity += amount
        return stock


    @staticmethod
    def remove_stock(stock, amount):

        ValidationService.validate_quantity(amount)
        ValidationService.validate_stock_update(
                stock.quantity,
                -amount
        ) 

        stock.quantity -= amount

        return stock
