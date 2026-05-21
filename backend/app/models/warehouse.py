from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Warehouse(Base):
    __tablename__ = "warehouses"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    location = Column(String(255))
    manager = Column(String(100))
    phone = Column(String(20))
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    stones = relationship("Stone", back_populates="warehouse")
    outgoing_transfers = relationship("Transfer", foreign_keys="Transfer.from_warehouse_id", back_populates="from_warehouse")
    incoming_transfers = relationship("Transfer", foreign_keys="Transfer.to_warehouse_id", back_populates="to_warehouse")
