from models.user import User


class UserService:

    @staticmethod
    def create_user(
            username,
            password_hash,
            role,
            branch_id=None
    ):
        return User(
                username=username
                password_hash=password_hash,
                role=role,
                branch_id=branch_id
        )

    @staticmethod
    def get_all_users(db):
        return db.query(User).all()

    @staticmethod
    def get_user_by_id(db, user_id):
        return (
                db.query(User)
                .filter_by(id=user_id)
                .first()
        )

    @staticmethod
    def assign_branch(
            user,
            branch_id
    ):
        if user is None:
            raise ValueError(
                    "User not found."
            )
        user.branch_id = branch_id
        return user

    @staticmethod
    def change_password(
            user,
            password_hash
    ):
        if user is None:
            raise ValueError(
                    "User not found."
            )
            user.password_hash = password_hash
            return user

    @staticmenthod
    def soft_delete_user(user):
        if user is None:
            raise ValueError(
                    "User does not exist."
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


    @staticmethod
    def get_active_users(db):
        return(
                db.query(User)
                .filter_by(is_deleted=False)
                .all()
        )

    @staticmethod
    def create_user(username, password, role):
        db = SessionLocal()
        user = User(
                username=username,
                password_hash=password,
                role=role
        )
        db.add(user)
        db.commit()
