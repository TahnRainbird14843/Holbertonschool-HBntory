class ValidationService:


    @staticmethod
    def validate_quantity(quantity):
        if not isinstance(quantity, int):
            raise ValueError(
                    "Quantity must be an integer."
            )

        if quantity <= 0:
            raise ValueError(
                    "Quantity must be greater than 0."
            )
            return True


    @staticmethod
    def validate_stock_update(current_quantity, change_amount):
        new_quantity = (current_quantity + change_amount)

        if new_quantity < 0:
            raise ValueError(
                    "Stock cannot become negative."
            )
            return True


    @staticmethod
    def validate_branch(branch):
        if branch is None:
            raise ValueError(
                    "Branch does not exist."
            )
            return True


    @staticmethod
    def validate_product_id(product_id):
        if not product_id:
            raise ValueError(
                    "Product ID is required."
            )
            return True


    @staticmethod
    def validate_active_user(user):
        if user.is_deleted:
            raise ValueError(
                    "User deleted."
            )
            return True


    @staticmethod
    def parse_quantity(value):
  
        try:
            return int(str(value).strip())
        except ValueError:
            raise ValueError(
                    "Quantity must be an integer."
            )