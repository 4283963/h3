from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models.stone import TargetProductType


class ProcessingRecordBase(BaseModel):
    operator: Optional[str] = None
    processing_type: Optional[str] = "去皮"
    target_type: Optional[TargetProductType] = None
    weight_before: float = Field(..., gt=0)
    weight_after: float = Field(..., gt=0)
    remarks: Optional[str] = None


class ProcessingRecordCreate(ProcessingRecordBase):
    stone_id: int


class ProcessingRecordResponse(ProcessingRecordBase):
    id: int
    stone_id: int
    loss_weight: float
    loss_rate: float
    created_at: datetime

    class Config:
        from_attributes = True


class ProcessingUpdateRequest(BaseModel):
    target_type: Optional[TargetProductType] = None
    operator: Optional[str] = None
    weight_after: float = Field(..., gt=0)
    remarks: Optional[str] = None
