from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum as PyEnum
from app.core.database import Base


class TransferStatus(str, PyEnum):
    PENDING = "待发货"
    SHIPPED = "已发货"
    IN_TRANSIT = "运输中"
    RECEIVED = "已收货"
    CANCELLED = "已取消"


class Transfer(Base):
    __tablename__ = "transfers"

    id = Column(Integer, primary_key=True, index=True)
    transfer_no = Column(String(50), unique=True, index=True, nullable=False)
    stone_id = Column(Integer, ForeignKey("stones.id"), nullable=False)
    from_warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False)
    to_warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False)
    status = Column(Enum(TransferStatus), default=TransferStatus.PENDING, nullable=False)
    weight = Column(Float)
    shipper = Column(String(100))
    tracking_no = Column(String(100))
    shipped_at = Column(DateTime(timezone=True))
    received_at = Column(DateTime(timezone=True))
    remarks = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    stone = relationship("Stone")
    from_warehouse = relationship("Warehouse", foreign_keys=[from_warehouse_id], back_populates="outgoing_transfers")
    to_warehouse = relationship("Warehouse", foreign_keys=[to_warehouse_id], back_populates="incoming_transfers")
