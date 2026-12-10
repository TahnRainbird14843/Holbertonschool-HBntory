from database.database import SessionLocal
from database.models.branch import Branch
from database.models.user import User
from database.models.stock import Stock


def initialize_database():
    db = SessionLocal()
    try:
        if db.query(User).filter_by(username="admin").first():
            print("Database already initialised")
            return

        canberra = Branch(name="Canberra")
        melbourne = Branch(name="Melbourne")
        db.add_all([canberra, melbourne])
        db.commit()

        admin_password = os.environ.get("ADMIN_PASSWORD", "ChangeMe123!")
        db.add(User(
            username="admin",
            password_hash=generate_password_hash(admin_password),
            role="admin",
            branch_id=None
    )

    db.add(admin)
    db.commit()

    # Common users for testing, one per branch
    canberra_user = User(
            username="canberra_user",
            password_hash="password",
            role="user",
            branch_id=canberra.id
    )

    melbourne_user = User(
            username="melbourne_user",
            password_hash="password",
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
            Stock(branch_id=canberra.id, product_id="P1001", quantity=20),
            Stock(branch_id=melbourne.id, product_id="P1001", quantity=15),
        ])
        db.commit()

        print("Database initialized successfully")
    finally:
        db.close()


if __name__ == "__main__":
    initialize_database()
