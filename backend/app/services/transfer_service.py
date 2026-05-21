from sqlalchemy.orm import Session
from typing import List, Optional
from fastapi import HTTPException
from datetime import datetime
from app.models.transfer import Transfer, TransferStatus
from app.models.stone import Stone, StoneStatus as StoneStatusEnum
from app.models.warehouse import Warehouse
from app.schemas.transfer import TransferCreate, TransferUpdate


class TransferService:
    def __init__(self, db: Session):
        self.db = db

    def _generate_transfer_no(self) -> str:
        today = datetime.now().strftime("%Y%m%d")
        count = self.db.query(Transfer).filter(
            Transfer.transfer_no.like(f"TR-{today}%")
        ).count()
        return f"TR-{today}-{count + 1:04d}"

    def get_transfer(self, transfer_id: int) -> Optional[Transfer]:
        return self.db.query(Transfer).filter(Transfer.id == transfer_id).first()

    def get_transfer_by_no(self, transfer_no: str) -> Optional[Transfer]:
        return self.db.query(Transfer).filter(Transfer.transfer_no == transfer_no).first()

    def get_transfers(
        self,
        skip: int = 0,
        limit: int = 100,
        status: Optional[TransferStatus] = None,
        from_warehouse_id: Optional[int] = None,
        to_warehouse_id: Optional[int] = None,
    ) -> List[Transfer]:
        query = self.db.query(Transfer)
        if status:
            query = query.filter(Transfer.status == status)
        if from_warehouse_id:
            query = query.filter(Transfer.from_warehouse_id == from_warehouse_id)
        if to_warehouse_id:
            query = query.filter(Transfer.to_warehouse_id == to_warehouse_id)
        return query.order_by(Transfer.created_at.desc()).offset(skip).limit(limit).all()

    def create_transfer(self, transfer_data: TransferCreate) -> Transfer:
        stone = self.db.query(Stone).filter(Stone.id == transfer_data.stone_id).first()
        if not stone:
            raise HTTPException(status_code=404, detail="原石不存在")
        if stone.warehouse_id != transfer_data.from_warehouse_id:
            raise HTTPException(status_code=400, detail="原石不在调出仓库")
        if stone.status in [StoneStatusEnum.SOLD, StoneStatusEnum.SCRAPPED]:
            raise HTTPException(status_code=400, detail="该原石状态不允许调拨")
        if transfer_data.from_warehouse_id == transfer_data.to_warehouse_id:
            raise HTTPException(status_code=400, detail="调入调出仓库不能相同")

        from_wh = self.db.query(Warehouse).filter(Warehouse.id == transfer_data.from_warehouse_id).first()
        to_wh = self.db.query(Warehouse).filter(Warehouse.id == transfer_data.to_warehouse_id).first()
        if not from_wh or not to_wh:
            raise HTTPException(status_code=404, detail="仓库不存在")

        transfer = Transfer(
            **transfer_data.model_dump(),
            transfer_no=self._generate_transfer_no(),
        )
        self.db.add(transfer)
        self.db.commit()
        self.db.refresh(transfer)
        return transfer

    def update_transfer(self, transfer_id: int, transfer_data: TransferUpdate) -> Transfer:
        transfer = self.get_transfer(transfer_id)
        if not transfer:
            raise HTTPException(status_code=404, detail="调拨单不存在")
        if transfer.status not in [TransferStatus.PENDING]:
            raise HTTPException(status_code=400, detail="该调拨单状态不允许修改")

        update_data = transfer_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(transfer, key, value)
        self.db.commit()
        self.db.refresh(transfer)
        return transfer

    def update_status(self, transfer_id: int, status: TransferStatus) -> Transfer:
        transfer = self.get_transfer(transfer_id)
        if not transfer:
            raise HTTPException(status_code=404, detail="调拨单不存在")

        if status == TransferStatus.SHIPPED and transfer.status == TransferStatus.PENDING:
            transfer.shipped_at = datetime.now()
            stone = self.db.query(Stone).filter(Stone.id == transfer.stone_id).first()
            if stone:
                stone.status = StoneStatusEnum.TRANSFERRED
                stone.warehouse_id = None

        elif status == TransferStatus.RECEIVED and transfer.status in [TransferStatus.SHIPPED, TransferStatus.IN_TRANSIT]:
            transfer.received_at = datetime.now()
            stone = self.db.query(Stone).filter(Stone.id == transfer.stone_id).first()
            if stone:
                stone.status = StoneStatusEnum.IN_STOCK
                stone.warehouse_id = transfer.to_warehouse_id

        elif status == TransferStatus.CANCELLED and transfer.status in [TransferStatus.PENDING]:
            pass

        transfer.status = status
        self.db.commit()
        self.db.refresh(transfer)
        return transfer

    def delete_transfer(self, transfer_id: int) -> None:
        transfer = self.get_transfer(transfer_id)
        if not transfer:
            raise HTTPException(status_code=404, detail="调拨单不存在")
        if transfer.status not in [TransferStatus.PENDING, TransferStatus.CANCELLED]:
            raise HTTPException(status_code=400, detail="该调拨单状态不允许删除")
        self.db.delete(transfer)
        self.db.commit()
