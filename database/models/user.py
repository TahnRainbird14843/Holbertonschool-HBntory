from sqlalchemy import (
        Column,
        Integer,
        String,
        Boolean,
        ForeignKey
)
from sqlalchemy.orm import relationship
from database.database_vars import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)

    username = Column(
            String(50),
            unique=True,
            nullable=False
    )

    password_hash = Column(
            String(255),
            nullable=False
    )

    role = Column(
            String(20),
            nullable=False
    )

    branch_id = Column(
            Integer,
            ForeignKey("branches.id"),
            nullable=False
    )

    is_deleted = Column(
            Boolean,
            default=False
    )

    branch = relationship(
            "Branch",
            back_populates="users"
    )