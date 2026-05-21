from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.services.warehouse_service import WarehouseService
from app.schemas.warehouse import WarehouseCreate, WarehouseUpdate, WarehouseResponse, WarehouseInventory

router = APIRouter(prefix="/api/v1/warehouses", tags=["仓库管理"])


@router.get("", response_model=List[WarehouseResponse])
def get_warehouses(db: Session = Depends(get_db)):
    service = WarehouseService(db)
    return service.get_all_warehouses()


@router.post("", response_model=WarehouseResponse, status_code=201)
def create_warehouse(warehouse_data: WarehouseCreate, db: Session = Depends(get_db)):
    service = WarehouseService(db)
    return service.create_warehouse(warehouse_data)


@router.get("/inventories", response_model=List[WarehouseInventory])
def get_all_inventories(db: Session = Depends(get_db)):
    service = WarehouseService(db)
    return service.get_all_inventories()


@router.get("/{warehouse_id}", response_model=WarehouseResponse)
def get_warehouse(warehouse_id: int, db: Session = Depends(get_db)):
    service = WarehouseService(db)
    warehouse = service.get_warehouse(warehouse_id)
    if not warehouse:
        raise HTTPException(status_code=404, detail="仓库不存在")
    return warehouse


@router.put("/{warehouse_id}", response_model=WarehouseResponse)
def update_warehouse(warehouse_id: int, warehouse_data: WarehouseUpdate, db: Session = Depends(get_db)):
    service = WarehouseService(db)
    return service.update_warehouse(warehouse_id, warehouse_data)


@router.delete("/{warehouse_id}", status_code=204)
def delete_warehouse(warehouse_id: int, db: Session = Depends(get_db)):
    service = WarehouseService(db)
    service.delete_warehouse(warehouse_id)


@router.get("/{warehouse_id}/inventory", response_model=WarehouseInventory)
def get_warehouse_inventory(warehouse_id: int, db: Session = Depends(get_db)):
    service = WarehouseService(db)
    return service.get_inventory(warehouse_id)
