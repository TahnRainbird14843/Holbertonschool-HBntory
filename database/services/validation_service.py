class ValidationService:
    """Provides a list of functions that are used to check data"""


    @staticmethod
    def validate_quantity(quantity):
        """Raises an error if the quantity is not a whole number above 0"""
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
        """Raises an error if the change would make the stock negative"""
        new_quantity = (current_quantity + change_amount)

        if new_quantity < 0:
            raise ValueError(
                    "Stock cannot become negative."
            )
            return True


    @staticmethod
    def validate_branch(branch):
        """Raises an error if the branch does not exist"""
        if branch is None:
            raise ValueError(
                    "Branch does not exist."
            )
            return True


    @staticmethod
    def validate_product_id(product_id):
        """Raises an error if the product ID is empty"""
        if not product_id:
            raise ValueError(
                    "Product ID is required."
            )
            return True


    @staticmethod
    def validate_active_user(user):
        """Raises an error if the user is soft deleted"""
        if user.is_deleted:
            raise ValueError(
                    "User deleted."
            )
            return True


    @staticmethod
    def parse_quantity(value):
        """This turns the text from a form into a whole number.
        Raises an error if it is not a whole number.
        """
        try:
            return int(str(value).strip())
        except ValueError:
            raise ValueError(
                    "Quantity must be an integer."
            )
