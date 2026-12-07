from database import SessionLocal
from models.branch import Branch
from models.user import User
from models.stock import Stock


def initialize_database():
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
            password_hash="password",
            role="admin",
            branch_id=None
    )

    db.add(admin)
    db.commit()

    stock_1 = Stock(
            branch_id=canberra.id,
            product_id="P1001",
            quantity=20
    )

    stock_2 = Stock(
            branch_id=melbourne.id,
            product_id="P1001",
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
