from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.services.stone_service import StoneService
from app.schemas.stone import StoneCreate, StoneUpdate, StoneResponse, StoneSliceRequest, StoneFamilyTree
from app.models.stone import StoneStatus, StoneType, MineField

router = APIRouter(prefix="/api/v1/stones", tags=["原石管理"])


@router.get("", response_model=List[StoneResponse])
def get_stones(
    skip: int = 0,
    limit: int = 100,
    status: Optional[StoneStatus] = None,
    mine_field: Optional[MineField] = None,
    warehouse_id: Optional[int] = None,
    type: Optional[StoneType] = None,
    db: Session = Depends(get_db),
):
    service = StoneService(db)
    return service.get_stones(
        skip=skip, limit=limit, status=status,
        mine_field=mine_field, warehouse_id=warehouse_id, type=type
    )


@router.post("", response_model=StoneResponse, status_code=201)
def create_stone(stone_data: StoneCreate, db: Session = Depends(get_db)):
    service = StoneService(db)
    return service.create_stone(stone_data)


@router.get("/family-trees", response_model=List[StoneFamilyTree])
def get_all_family_trees(db: Session = Depends(get_db)):
    service = StoneService(db)
    return service.get_all_root_stones()


@router.get("/{stone_id}", response_model=StoneResponse)
def get_stone(stone_id: int, db: Session = Depends(get_db)):
    service = StoneService(db)
    stone = service.get_stone(stone_id)
    if not stone:
        raise HTTPException(status_code=404, detail="原石不存在")
    return stone


@router.put("/{stone_id}", response_model=StoneResponse)
def update_stone(stone_id: int, stone_data: StoneUpdate, db: Session = Depends(get_db)):
    service = StoneService(db)
    return service.update_stone(stone_id, stone_data)


@router.delete("/{stone_id}", status_code=204)
def delete_stone(stone_id: int, db: Session = Depends(get_db)):
    service = StoneService(db)
    service.delete_stone(stone_id)


@router.post("/{stone_id}/slice", response_model=List[StoneResponse], status_code=201)
def slice_stone(stone_id: int, slice_request: StoneSliceRequest, db: Session = Depends(get_db)):
    service = StoneService(db)
    return service.slice_stone(stone_id, slice_request)


@router.get("/{stone_id}/family-tree", response_model=StoneFamilyTree)
def get_family_tree(stone_id: int, db: Session = Depends(get_db)):
    service = StoneService(db)
    tree = service.get_family_tree(stone_id)
    if not tree:
        raise HTTPException(status_code=404, detail="原石不存在")
    return tree


@router.get("/{stone_id}/root", response_model=StoneFamilyTree)
def get_root_stone(stone_id: int, db: Session = Depends(get_db)):
    service = StoneService(db)
    root = service.get_root_stone(stone_id)
    if not root:
        raise HTTPException(status_code=404, detail="原石不存在")
    return root
