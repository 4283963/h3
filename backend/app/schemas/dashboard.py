from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class WarehouseValuation(BaseModel):
    warehouse_id: int
    warehouse_name: str
    total_stones: int
    total_weight: float
    original_value: float
    current_value: float
    loss_amount: float
    loss_rate: float
    stone_count: int
    processing_count: int


class CostDashboardResponse(BaseModel):
    total_original_value: float
    total_current_value: float
    total_loss_amount: float
    overall_loss_rate: float
    warehouse_valuations: List[WarehouseValuation]
    high_loss_count: int
    recent_alerts: int
    last_updated: datetime
