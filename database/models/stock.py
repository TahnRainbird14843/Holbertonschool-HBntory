from sqlalchemy import (
        Column,
        Integer,
        String,
        ForeignKey
)
from sqlalchemy.orm import relationship
from database.database_vars import Base


class Stock(Base):
    __tablename__ = "stock"

    id = Column(Integer, primary_key=True)

    branch_id = Column(
            Integer,
            ForeignKey("branches.id"),
            nullable=False
    )

    product_id = Column(
            String(100),
            nullable=False
    )

    quantity = Column(
            Integer,
            nullable=False,
            default=0
    )

    branch = relationship(
            "Branch",
            back_populates="stock"
    )