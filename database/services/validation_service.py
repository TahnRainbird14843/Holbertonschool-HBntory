class ValidationService:

    @staticmethod
    def validate_quantity(quantity):
        # bool is a subclass of int, so reject it explicitly
        if not isinstance(quantity, int) or isinstance(quantity, bool):
            raise ValueError("Quantity must be an integer.")
        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0.")
        return True

    @staticmethod
    def validate_stock_update(current_quantity, change_amount):
        if current_quantity + change_amount < 0:
            raise ValueError("Stock cannot become negative.")
        return True

    @staticmethod
    def validate_branch(branch):
        if branch is None:
            raise ValueError("Branch does not exist.")
        return True

    @staticmethod
    def validate_product_id(product_id):
        """Returns the cleaned product id."""
        if not isinstance(product_id, str) or not product_id.strip():
            raise ValueError("Product ID is required.")
        return product_id.strip()

    @staticmethod
    def validate_active_user(user):
        if user.is_deleted:
            raise ValueError("User deleted.")
        return True