from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models.stone import StoneStatus, StoneType, MineField


class StoneImageBase(BaseModel):
    image_url: str
    description: Optional[str] = None


class StoneImageResponse(StoneImageBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class StoneBase(BaseModel):
    name: Optional[str] = None
    mine_field: MineField = MineField.OTHER
    weight: float = Field(..., gt=0)
    length: Optional[float] = None
    width: Optional[float] = None
    height: Optional[float] = None
    skin_color: Optional[str] = None
    skin_feature: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    warehouse_id: Optional[int] = None


class StoneCreate(StoneBase):
    code: str


class StoneUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[StoneStatus] = None
    mine_field: Optional[MineField] = None
    weight: Optional[float] = Field(None, gt=0)
    length: Optional[float] = None
    width: Optional[float] = None
    height: Optional[float] = None
    skin_color: Optional[str] = None
    skin_feature: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    warehouse_id: Optional[int] = None


class SliceChildCreate(BaseModel):
    weight: float = Field(..., gt=0)
    length: Optional[float] = None
    width: Optional[float] = None
    height: Optional[float] = None
    description: Optional[str] = None
    image_url: Optional[str] = None


class StoneSliceRequest(BaseModel):
    children: List[SliceChildCreate]


class StoneResponse(StoneBase):
    id: int
    code: str
    type: StoneType
    status: StoneStatus
    parent_id: Optional[int] = None
    slice_order: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    children: List["StoneResponse"] = []
    images: List[StoneImageResponse] = []

    class Config:
        from_attributes = True


StoneResponse.model_rebuild()


class StoneFamilyTree(StoneResponse):
    children: List["StoneFamilyTree"] = []


StoneFamilyTree.model_rebuild()
