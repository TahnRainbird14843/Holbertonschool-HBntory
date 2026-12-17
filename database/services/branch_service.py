"""Provides the functions to create and find a branch"""

from database.models.branch import Branch


class BranchService:
    """Provides a list of functions that are used for the branches"""

    @staticmethod
    def create_branch(
            name
    ):
        """This creates a branch, but does not save it to the database"""

        return Branch(
                name=name
        )

    @staticmethod
    def get_all_branches(db):
        """Returns all the branches in the database"""
        return db.query(
                Branch
        ).all()

    @staticmethod
    def get_branch_by_id(
            db,
            branch_id
    ):
        """Returns a branch with a specific ID, or None if not found"""

        return (
                db.query(Branch)
                .filter_by(id=branch_id)
                .first()
        )

    @staticmethod
    def get_branch_by_name(
            db,
            name
    ):
        """Returns a branch with a specific name, or None if not found"""

        return (
                db.query(Branch)
                .filter_by(name=name)
                .first()
        )
