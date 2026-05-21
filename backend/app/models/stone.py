from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum as PyEnum
from app.core.database import Base


class StoneStatus(str, PyEnum):
    PENDING = "待处理"
    IN_STOCK = "在库"
    SLICED = "已切片"
    PROCESSING = "加工中"
    FINISHED = "已成品"
    TRANSFERRED = "调拨中"
    SOLD = "已售出"
    SCRAPPED = "已报废"


class StoneType(str, PyEnum):
    RAW = "主石"
    SLICE = "子石"


class MineField(str, PyEnum):
    QIE_MO = "切莫"
    HOU_JIANG = "后江"
    PA_GAN = "帕敢"
    MU_Na = "木那"
    KA_CHANG = "会卡"
    MA_MO = "抹岗"
    OTHER = "其他"


class TargetProductType(str, PyEnum):
    RING = "戒面"
    BRACELET = "手镯"
    PENDANT = "挂件"
    BEADS = "珠子"
    CARVING = "雕件"
    ROUGH = "原石"
    OTHER = "其他"


class Stone(Base):
    __tablename__ = "stones"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100))
    type = Column(Enum(StoneType), default=StoneType.RAW, nullable=False)
    status = Column(Enum(StoneStatus), default=StoneStatus.IN_STOCK, nullable=False)
    mine_field = Column(Enum(MineField), default=MineField.OTHER, nullable=False)
    weight = Column(Float, nullable=False)
    original_weight = Column(Float)
    length = Column(Float)
    width = Column(Float)
    height = Column(Float)
    skin_color = Column(String(50))
    skin_feature = Column(Text)
    description = Column(Text)
    image_url = Column(String(255))
    loss_rate = Column(Float, default=0.0)
    target_type = Column(Enum(TargetProductType))
    estimated_value = Column(Float, default=0.0)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=True)
    parent_id = Column(Integer, ForeignKey("stones.id"), nullable=True)
    slice_order = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    parent = relationship("Stone", remote_side=[id], back_populates="children")
    children = relationship("Stone", back_populates="parent", cascade="all, delete-orphan")
    warehouse = relationship("Warehouse", back_populates="stones")
    images = relationship("StoneImage", back_populates="stone", cascade="all, delete-orphan")
    processing_records = relationship("ProcessingRecord", back_populates="stone", cascade="all, delete-orphan")


class StoneImage(Base):
    __tablename__ = "stone_images"

    id = Column(Integer, primary_key=True, index=True)
    stone_id = Column(Integer, ForeignKey("stones.id"), nullable=False)
    image_url = Column(String(255), nullable=False)
    description = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    stone = relationship("Stone", back_populates="images")


class ProcessingRecord(Base):
    __tablename__ = "processing_records"

    id = Column(Integer, primary_key=True, index=True)
    stone_id = Column(Integer, ForeignKey("stones.id"), nullable=False)
    operator = Column(String(100))
    processing_type = Column(String(50))
    target_type = Column(Enum(TargetProductType))
    weight_before = Column(Float, nullable=False)
    weight_after = Column(Float, nullable=False)
    loss_weight = Column(Float, nullable=False)
    loss_rate = Column(Float, nullable=False)
    remarks = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    stone = relationship("Stone", back_populates="processing_records")


class AlertType(str, PyEnum):
    HIGH_LOSS = "高损耗预警"
    LOW_VALUE = "估值偏低"
    INVENTORY_ALERT = "库存预警"
    OTHER = "其他"


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(Enum(AlertType), nullable=False)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    stone_id = Column(Integer, ForeignKey("stones.id"))
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"))
    data = Column(Text)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    stone = relationship("Stone")
    warehouse = relationship("Warehouse")
