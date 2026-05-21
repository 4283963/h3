from sqlalchemy.orm import Session
from typing import List, Optional
from fastapi import HTTPException
from app.models.warehouse import Warehouse
from app.models.stone import Stone
from app.schemas.warehouse import WarehouseCreate, WarehouseUpdate, WarehouseInventory, WarehouseInventoryItem


class WarehouseService:
    def __init__(self, db: Session):
        self.db = db

    def get_warehouse(self, warehouse_id: int) -> Optional[Warehouse]:
        return self.db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()

    def get_warehouse_by_code(self, code: str) -> Optional[Warehouse]:
        return self.db.query(Warehouse).filter(Warehouse.code == code).first()

    def get_all_warehouses(self) -> List[Warehouse]:
        return self.db.query(Warehouse).all()

    def create_warehouse(self, warehouse_data: WarehouseCreate) -> Warehouse:
        if self.get_warehouse_by_code(warehouse_data.code):
            raise HTTPException(status_code=400, detail="仓库编号已存在")
        warehouse = Warehouse(**warehouse_data.model_dump())
        self.db.add(warehouse)
        self.db.commit()
        self.db.refresh(warehouse)
        return warehouse

    def update_warehouse(self, warehouse_id: int, warehouse_data: WarehouseUpdate) -> Warehouse:
        warehouse = self.get_warehouse(warehouse_id)
        if not warehouse:
            raise HTTPException(status_code=404, detail="仓库不存在")
        update_data = warehouse_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(warehouse, key, value)
        self.db.commit()
        self.db.refresh(warehouse)
        return warehouse

    def delete_warehouse(self, warehouse_id: int) -> None:
        warehouse = self.get_warehouse(warehouse_id)
        if not warehouse:
            raise HTTPException(status_code=404, detail="仓库不存在")
        if warehouse.stones:
            raise HTTPException(status_code=400, detail="该仓库还有库存，无法删除")
        self.db.delete(warehouse)
        self.db.commit()

    def get_inventory(self, warehouse_id: int) -> WarehouseInventory:
        warehouse = self.get_warehouse(warehouse_id)
        if not warehouse:
            raise HTTPException(status_code=404, detail="仓库不存在")

        stones = self.db.query(Stone).filter(
            Stone.warehouse_id == warehouse_id,
            Stone.status != "已报废",
            Stone.status != "已售出"
        ).all()

        items = [
            WarehouseInventoryItem(
                stone_id=stone.id,
                stone_code=stone.code,
                stone_name=stone.name,
                stone_type=stone.type.value,
                weight=stone.weight,
                status=stone.status.value,
            )
            for stone in stones
        ]

        return WarehouseInventory(
            warehouse_id=warehouse.id,
            warehouse_name=warehouse.name,
            total_count=len(items),
            total_weight=sum(item.weight for item in items),
            items=items,
        )

    def get_all_inventories(self) -> List[WarehouseInventory]:
        warehouses = self.get_all_warehouses()
        return [self.get_inventory(wh.id) for wh in warehouses]
