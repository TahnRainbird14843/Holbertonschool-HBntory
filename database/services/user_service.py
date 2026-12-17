from database.models.user import User
from database.database_vars import SessionLocal
from werkzeug.security import generate_password_hash

class UserService:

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
            password
    ):
        if user is None:
            raise ValueError(
                    "User not found."
            )
        user.password_hash = generate_password_hash(password)
        return user

    @staticmethod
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
    def create_user(username, password, role, branch_id, is_deleted=False):
        db = SessionLocal()

        existing_user = (
                db.query(User)
                .filter_by(username=username)
                .first()
        )

        if existing_user:
            raise ValueError(
                    "Username already exists."
            )

        user = User(
                username=username,
                password_hash=generate_password_hash(password),
                role=role,
                branch_id=branch_id,
                is_deleted=is_deleted
        )

        db.add(user)
        db.commit()
        return user
