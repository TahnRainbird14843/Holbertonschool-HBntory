class UserService:

    @staticmenthod
    def soft_delete_user(user):
        id user is None:
            raise ValueError(
                    "User does not ecist."
            )
        user.is_deleted = True
        return user


    @staticmethod
    def restore_user(user):
        if user is None:
            raise ValueError(
                    "User not found."
            )
            user.is_deleted = False
            return user
