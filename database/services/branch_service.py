from models.branch import Branch


class BranchService:

    @staticmethod
    def create_branch(
            name
    ):

        return Branch(
                name=name
        )

    @staticmethod
    def get_all_branches(db):
        name=name
    )

    @staticmethod
    def get_all_branches(db):
        return db.query(
                Branch
        ).all()

    @staticmethod
    def get_branch_by_id(
            db,
            branch_id
    ):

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

        return (
                db.query(Branch)
                .filter_by(name=name)
                .first()
        )
