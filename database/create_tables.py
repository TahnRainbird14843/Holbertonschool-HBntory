from database.database import engine, Base
from database.models.branch import Branch  # noqa: F401  (registers the table)
from database.models.user import User      # noqa: F401
from database.models.stock import Stock    # noqa: F401


def create_tables():
    Base.metadata.create_all(engine)
    print("Tables created successfully")


if __name__ == "__main__":
    create_tables()
