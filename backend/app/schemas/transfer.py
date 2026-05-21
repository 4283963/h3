from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.transfer import TransferStatus


class TransferBase(BaseModel):
    stone_id: int
    from_warehouse_id: int
    to_warehouse_id: int
    weight: Optional[float] = None
    shipper: Optional[str] = None
    tracking_no: Optional[str] = None
    remarks: Optional[str] = None


class TransferCreate(TransferBase):
    pass


class TransferUpdate(BaseModel):
    from_warehouse_id: Optional[int] = None
    to_warehouse_id: Optional[int] = None
    weight: Optional[float] = None
    shipper: Optional[str] = None
    tracking_no: Optional[str] = None
    remarks: Optional[str] = None


class TransferStatusUpdate(BaseModel):
    status: TransferStatus


class TransferResponse(TransferBase):
    id: int
    transfer_no: str
    status: TransferStatus
    shipped_at: Optional[datetime] = None
    received_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
