from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.services.processing_service import ProcessingService
from app.schemas.processing import ProcessingRecordCreate, ProcessingRecordResponse, ProcessingUpdateRequest
from app.models.stone import Stone

router = APIRouter(prefix="/api/v1/processing", tags=["加工管理"])


@router.get("/records", response_model=List[ProcessingRecordResponse])
def get_processing_records(
    stone_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    service = ProcessingService(db)
    return service.get_processing_records(stone_id=stone_id, skip=skip, limit=limit)


@router.get("/records/{record_id}", response_model=ProcessingRecordResponse)
def get_processing_record(record_id: int, db: Session = Depends(get_db)):
    service = ProcessingService(db)
    record = service.get_processing_record(record_id)
    if not record:
        raise HTTPException(status_code=404, detail="加工记录不存在")
    return record


@router.post("/records", response_model=ProcessingRecordResponse, status_code=201)
def create_processing_record(record_data: ProcessingRecordCreate, db: Session = Depends(get_db)):
    service = ProcessingService(db)
    return service.create_processing_record(record_data)


@router.patch("/stones/{stone_id}/process", response_model=dict)
def update_stone_processing(
    stone_id: int,
    update_data: ProcessingUpdateRequest,
    db: Session = Depends(get_db),
):
    service = ProcessingService(db)
    stone = service.update_stone_processing(stone_id, update_data)
    return {
        "id": stone.id,
        "code": stone.code,
        "weight": stone.weight,
        "loss_rate": stone.loss_rate,
        "status": stone.status,
        "target_type": stone.target_type,
    }


@router.patch("/stones/{stone_id}/finish", response_model=dict)
def mark_stone_finished(stone_id: int, db: Session = Depends(get_db)):
    service = ProcessingService(db)
    stone = service.mark_as_finished(stone_id)
    return {
        "id": stone.id,
        "code": stone.code,
        "status": stone.status,
    }
