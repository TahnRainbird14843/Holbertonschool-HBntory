from database import engine, Base
from models.branch import Branch
from models.user import User
from models.stock import Stock

Base.metadata.create_all(bind=engine)

print("Tables created successfully")
