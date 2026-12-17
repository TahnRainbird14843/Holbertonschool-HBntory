from database.database_vars import SessionLocal
from database.models.branch import Branch
from database.models.user import User
from database.models.stock import Stock
from werkzeug.security import generate_password_hash


def initialize_database():
        """This adds the sample branches, users and stock to the database"""
    db = SessionLocal()

    canberra = Branch(name="Canberra")

    melbourne = Branch(name="Melbourne")

    db.add_all([
        canberra,
        melbourne
    ])

    db.commit()

    admin = User(
            username="admin",
            password_hash=generate_password_hash("password"),
            role="admin",
            branch_id=None
    )

    db.add(admin)
    db.commit()
    
    canberra_user = User(
            username="canberra_user",
            password_hash=generate_password_hash("password"),
            role="user",
            branch_id=canberra.id
    )

    melbourne_user = User(
            username="melbourne_user",
            password_hash=generate_password_hash("password"),
            role="user",
            branch_id=melbourne.id
    )

    db.add_all([
        canberra_user,
        melbourne_user
    ])
    db.commit()

    stock_1 = Stock(
            branch_id=canberra.id,
            product_id="HB-LAP-1001",
            quantity=20
    )

    stock_2 = Stock(
            branch_id=melbourne.id,
            product_id="HB-LAP-1001",
            quantity=15
    )

    db.add_all([
        stock_1,
        stock_2
    ])

    db.commit()

    print("Database initialized successfully")



if __name__ == "__main__":
    initialize_database()
