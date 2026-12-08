from database.database import engine, Base
from database.models.branch import Branch
from database.models.user import User
from database.models.stock import Stock

Base.metadata.create_all(bind=engine)

print("Tables created successfully")
