from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
<<<<<<< HEAD
<<<<<<< HEAD

=======
>>>>>>> d110f26 (small import fixes and created ai agent responses within the webpage)
=======
>>>>>>> origin
from database.database import Base


class Stock(Base):
    __tablename__ = "stock"

    id = Column(Integer, primary_key=True)

    # Stock belongs to a branch, not to a user, so deactivating a user
    # can never affect it.
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)

    product_id = Column(String(100), nullable=False)

    quantity = Column(Integer, nullable=False, default=0)

    branch = relationship("Branch", back_populates="stock")
