from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
<<<<<<< HEAD
<<<<<<< HEAD

=======
>>>>>>> d110f26 (small import fixes and created ai agent responses within the webpage)
=======
>>>>>>> origin
from database.database import Base


class Branch(Base):
    __tablename__ = "branches"

    id = Column(Integer, primary_key=True)

    name = Column(String(100), unique=True, nullable=False)

    # No delete cascade: removing a user or branch never removes stock rows.
    users = relationship("User", back_populates="branch")
    stock = relationship("Stock", back_populates="branch")
