from datetime import datetime

from sqlalchemy import Column, Integer, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class GroupTransaction(Base):
    __tablename__ = "group_transactions"

    __table_args__ = (UniqueConstraint("group_id", "transaction_id"),)

    id = Column(Integer, primary_key=True)

    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False)
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=False)

    group = relationship("Group", back_populates="group_transactions")
    transaction = relationship("Transaction", back_populates="group_transactions")