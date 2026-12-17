from database.models.user import User
from database.database_vars import SessionLocal
from werkzeug.security import generate_password_hash

class UserService:
    """Provides a list of functions that is used for the users account"""

    @staticmethod
    def get_all_users(db):
        """Recieves all useser in the database, including the soft deleted ones"""
        return db.query(User).all()

    @staticmethod
    def get_user_by_id(db, user_id):
        """Return a user with a specific ID, else raise error (User not found)"""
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
        """This sets the branch of the USER. 
        will raise an error if the USER is not assigned or missing.
        """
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
        """Replaces the USER PASSWORD with HASH's"""
        if user is None:
            raise ValueError(
                    "User not found."
            )
        user.password_hash = generate_password_hash(password)
        return user

    @staticmethod
    def soft_delete_user(user):
        """Set the selected user and deletes, but still maintains the users information.
        Raises an error that user does not exist if it is not in the database"""
        if user is None:
            raise ValueError(
                    "User does not exist."
            )
        user.is_deleted = True
        return user


    @staticmethod
    def restore_user(user):
        """This reactivates a selected soft delete user.
        It will raise an error is the user is missing
        """
        if user is None:
            raise ValueError(
                    "User not found."
            )
        user.is_deleted = False
        return user


    @staticmethod
    def get_active_users(db):
        """This returns the list of all USERS that are not soft deleted"""
        return(
                db.query(User)
                .filter_by(is_deleted=False)
                .all()
        )

    @staticmethod
    def create_user(username, password, role, branch_id, is_deleted=False):
        """Create and commit a user with a hashed password.

        branch_id is the branch to assign, or None for no branch.
        is_deleted is accepted but not currently used.

        Error is raised when The username is already taken.
        """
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
