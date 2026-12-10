from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import scoped_session


DATABASE_URL = "sqlite:///database/inventory.db"

engine = create_engine(DATABASE_URL)

SessionLocal = scoped_session(sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
))

Base = declarative_base()
