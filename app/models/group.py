from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Group(Base):
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)

    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    owner = relationship("User", back_populates="groups")
    group_members = relationship("GroupMember", back_populates="group", cascade="all, delete-orphan")
    group_transactions = relationship("GroupTransaction", back_populates="group", cascade="all, delete-orphan")