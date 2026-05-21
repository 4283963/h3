from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.services.transfer_service import TransferService
from app.schemas.transfer import TransferCreate, TransferUpdate, TransferResponse, TransferStatusUpdate
from app.models.transfer import TransferStatus

router = APIRouter(prefix="/api/v1/transfers", tags=["调拨管理"])


@router.get("", response_model=List[TransferResponse])
def get_transfers(
    skip: int = 0,
    limit: int = 100,
    status: Optional[TransferStatus] = None,
    from_warehouse_id: Optional[int] = None,
    to_warehouse_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    service = TransferService(db)
    return service.get_transfers(
        skip=skip, limit=limit, status=status,
        from_warehouse_id=from_warehouse_id, to_warehouse_id=to_warehouse_id
    )


@router.post("", response_model=TransferResponse, status_code=201)
def create_transfer(transfer_data: TransferCreate, db: Session = Depends(get_db)):
    service = TransferService(db)
    return service.create_transfer(transfer_data)


@router.get("/{transfer_id}", response_model=TransferResponse)
def get_transfer(transfer_id: int, db: Session = Depends(get_db)):
    service = TransferService(db)
    transfer = service.get_transfer(transfer_id)
    if not transfer:
        raise HTTPException(status_code=404, detail="调拨单不存在")
    return transfer


@router.put("/{transfer_id}", response_model=TransferResponse)
def update_transfer(transfer_id: int, transfer_data: TransferUpdate, db: Session = Depends(get_db)):
    service = TransferService(db)
    return service.update_transfer(transfer_id, transfer_data)


@router.patch("/{transfer_id}/status", response_model=TransferResponse)
def update_transfer_status(transfer_id: int, status_update: TransferStatusUpdate, db: Session = Depends(get_db)):
    service = TransferService(db)
    return service.update_status(transfer_id, status_update.status)


@router.delete("/{transfer_id}", status_code=204)
def delete_transfer(transfer_id: int, db: Session = Depends(get_db)):
    service = TransferService(db)
    service.delete_transfer(transfer_id)
