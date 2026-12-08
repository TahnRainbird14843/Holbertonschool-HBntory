from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
<<<<<<< HEAD
<<<<<<< HEAD

=======
>>>>>>> d110f26 (small import fixes and created ai agent responses within the webpage)
=======
>>>>>>> origin
from database.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)

    username = Column(String(50), unique=True, nullable=False)

    password_hash = Column(String(255), nullable=False)

    role = Column(String(20), nullable=False)

    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=True)

    # Soft delete: a deactivated user keeps their row but cannot log in.
    is_deleted = Column(Boolean, nullable=False, default=False)

    branch = relationship("Branch", back_populates="users")
