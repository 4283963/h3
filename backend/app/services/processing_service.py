from sqlalchemy.orm import Session
from typing import List, Optional
from fastapi import HTTPException
from datetime import datetime
from app.models.stone import Stone, StoneStatus, ProcessingRecord, TargetProductType, Alert, AlertType
from app.schemas.processing import ProcessingRecordCreate, ProcessingUpdateRequest


LOSS_WARNING_THRESHOLD = 0.60


class ProcessingService:
    def __init__(self, db: Session):
        self.db = db

    def get_processing_records(self, stone_id: Optional[int] = None, skip: int = 0, limit: int = 100) -> List[ProcessingRecord]:
        query = self.db.query(ProcessingRecord)
        if stone_id:
            query = query.filter(ProcessingRecord.stone_id == stone_id)
        return query.order_by(ProcessingRecord.created_at.desc()).offset(skip).limit(limit).all()

    def get_processing_record(self, record_id: int) -> Optional[ProcessingRecord]:
        return self.db.query(ProcessingRecord).filter(ProcessingRecord.id == record_id).first()

    def create_processing_record(self, data: ProcessingRecordCreate) -> ProcessingRecord:
        stone = self.db.query(Stone).filter(Stone.id == data.stone_id).first()
        if not stone:
            raise HTTPException(status_code=404, detail="原石不存在")

        if data.weight_after >= data.weight_before:
            raise HTTPException(status_code=400, detail="加工后重量不能大于等于加工前重量")

        if stone.original_weight is None:
            stone.original_weight = stone.weight

        loss_weight = data.weight_before - data.weight_after
        loss_rate = loss_weight / data.weight_before if data.weight_before > 0 else 0

        record = ProcessingRecord(
            **data.model_dump(exclude_unset=True),
            loss_weight=loss_weight,
            loss_rate=loss_rate,
        )
        self.db.add(record)

        stone.weight = data.weight_after
        stone.loss_rate = (stone.original_weight - stone.weight) / stone.original_weight if stone.original_weight > 0 else 0

        if data.target_type:
            stone.target_type = data.target_type

        if loss_rate >= LOSS_WARNING_THRESHOLD:
            stone.status = StoneStatus.PROCESSING
            alert = Alert(
                type=AlertType.HIGH_LOSS,
                title=f"高损耗预警：{stone.code}",
                message=f"原石 {stone.code} 本次加工损耗率达到 {loss_rate * 100:.2f}%，超过预警阈值 60%。加工前重量: {data.weight_before}kg，加工后重量: {data.weight_after}kg",
                stone_id=stone.id,
                warehouse_id=stone.warehouse_id,
                data=f'{{"loss_rate": {loss_rate}, "weight_before": {data.weight_before}, "weight_after": {data.weight_after}}}',
            )
            self.db.add(alert)
        else:
            stone.status = StoneStatus.PROCESSING

        self.db.commit()
        self.db.refresh(record)
        return record

    def update_stone_processing(self, stone_id: int, data: ProcessingUpdateRequest) -> Stone:
        stone = self.db.query(Stone).filter(Stone.id == stone_id).first()
        if not stone:
            raise HTTPException(status_code=404, detail="原石不存在")

        if stone.original_weight is None:
            stone.original_weight = stone.weight

        if data.weight_after >= stone.weight:
            raise HTTPException(status_code=400, detail="加工后重量不能大于等于当前重量")

        loss_weight = stone.weight - data.weight_after
        loss_rate = loss_weight / stone.weight if stone.weight > 0 else 0

        cumulative_loss_rate = (stone.original_weight - data.weight_after) / stone.original_weight if stone.original_weight > 0 else 0

        record = ProcessingRecord(
            stone_id=stone_id,
            operator=data.operator,
            processing_type="继续加工",
            target_type=data.target_type,
            weight_before=stone.weight,
            weight_after=data.weight_after,
            loss_weight=loss_weight,
            loss_rate=loss_rate,
            remarks=data.remarks,
        )
        self.db.add(record)

        stone.weight = data.weight_after
        stone.loss_rate = cumulative_loss_rate
        if data.target_type:
            stone.target_type = data.target_type

        if cumulative_loss_rate >= LOSS_WARNING_THRESHOLD:
            alert = Alert(
                type=AlertType.HIGH_LOSS,
                title=f"高损耗预警：{stone.code}",
                message=f"原石 {stone.code} 累计损耗率达到 {cumulative_loss_rate * 100:.2f}%，超过预警阈值 60%。原始重量: {stone.original_weight}kg，当前重量: {data.weight_after}kg",
                stone_id=stone.id,
                warehouse_id=stone.warehouse_id,
                data=f'{{"cumulative_loss_rate": {cumulative_loss_rate}, "original_weight": {stone.original_weight}, "current_weight": {data.weight_after}}}',
            )
            self.db.add(alert)

        self.db.commit()
        self.db.refresh(stone)
        return stone

    def mark_as_finished(self, stone_id: int) -> Stone:
        stone = self.db.query(Stone).filter(Stone.id == stone_id).first()
        if not stone:
            raise HTTPException(status_code=404, detail="原石不存在")
        stone.status = StoneStatus.FINISHED
        self.db.commit()
        self.db.refresh(stone)
        return stone
