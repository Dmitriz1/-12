from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)

    transactions = relationship("Transaction", back_populates="user", cascade="all, delete-orphan")
    groups = relationship("Group", back_populates="owner")
    group_members = relationship("GroupMember", back_populates="member", cascade="all, delete-orphan")