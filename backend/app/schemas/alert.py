from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.stone import AlertType


class AlertResponse(BaseModel):
    id: int
    type: AlertType
    title: str
    message: str
    stone_id: Optional[int] = None
    warehouse_id: Optional[int] = None
    data: Optional[str] = None
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class AlertUpdate(BaseModel):
    is_read: bool
