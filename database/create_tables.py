from database.database_vars import engine, Base
from database.models.branch import Branch
from database.models.user import User
from database.models.stock import Stock


def create_tables():
    Base.metadata.create_all(engine)
    print("Tables created successfully")


if __name__ == "__main__":
    create_tables()
