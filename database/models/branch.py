from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database.database_vars import Base


class Branch(Base):
    __tablename__ = "branches"

    id = Column(Integer, primary_key=True)

    name = Column(
            String(100),
            nullable=False,
            unique=True
    )

    users = relationship(
            "User",
            back_populates="branch"
    )

    stock = relationship(
            "Stock",
            back_populates="branch"
    )