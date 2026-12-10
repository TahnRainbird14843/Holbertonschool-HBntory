from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import scoped_session


DATABASE_URL = "sqlite:///database/inventory.db"

engine = create_engine(DATABASE_URL)

<<<<<<< HEAD
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
=======
# One session per request, closed at the end of each request
# (see close_db_session in backoffice/web_api.py)
SessionLocal = scoped_session(sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
))
>>>>>>> 59c5c67 (added an import)

Base = declarative_base()
