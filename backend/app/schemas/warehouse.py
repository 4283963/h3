from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class WarehouseBase(BaseModel):
    code: str
    name: str
    location: Optional[str] = None
    manager: Optional[str] = None
    phone: Optional[str] = None
    description: Optional[str] = None


class WarehouseCreate(WarehouseBase):
    pass


class WarehouseUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    manager: Optional[str] = None
    phone: Optional[str] = None
    description: Optional[str] = None


class WarehouseResponse(WarehouseBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class WarehouseInventoryItem(BaseModel):
    stone_id: int
    stone_code: str
    stone_name: Optional[str]
    stone_type: str
    weight: float
    status: str


class WarehouseInventory(BaseModel):
    warehouse_id: int
    warehouse_name: str
    total_count: int
    total_weight: float
    items: List[WarehouseInventoryItem] = []
