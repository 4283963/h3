from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from fastapi import HTTPException
from datetime import datetime
from app.models.stone import Stone, StoneStatus, StoneType, MineField, StoneImage
from app.schemas.stone import StoneCreate, StoneUpdate, StoneSliceRequest, SliceChildCreate


class StoneService:
    def __init__(self, db: Session):
        self.db = db

    def get_stone(self, stone_id: int) -> Optional[Stone]:
        return self.db.query(Stone).filter(Stone.id == stone_id).first()

    def get_stone_by_code(self, code: str) -> Optional[Stone]:
        return self.db.query(Stone).filter(Stone.code == code).first()

    def get_stones(
        self,
        skip: int = 0,
        limit: int = 100,
        status: Optional[StoneStatus] = None,
        mine_field: Optional[MineField] = None,
        warehouse_id: Optional[int] = None,
        type: Optional[StoneType] = None,
    ) -> List[Stone]:
        query = self.db.query(Stone)
        if status:
            query = query.filter(Stone.status == status)
        if mine_field:
            query = query.filter(Stone.mine_field == mine_field)
        if warehouse_id:
            query = query.filter(Stone.warehouse_id == warehouse_id)
        if type:
            query = query.filter(Stone.type == type)
        return query.offset(skip).limit(limit).all()

    def create_stone(self, stone_data: StoneCreate) -> Stone:
        if self.get_stone_by_code(stone_data.code):
            raise HTTPException(status_code=400, detail="原石编号已存在")
        stone = Stone(**stone_data.model_dump())
        self.db.add(stone)
        self.db.commit()
        self.db.refresh(stone)
        return stone

    def update_stone(self, stone_id: int, stone_data: StoneUpdate) -> Stone:
        stone = self.get_stone(stone_id)
        if not stone:
            raise HTTPException(status_code=404, detail="原石不存在")
        update_data = stone_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(stone, key, value)
        self.db.commit()
        self.db.refresh(stone)
        return stone

    def delete_stone(self, stone_id: int) -> None:
        stone = self.get_stone(stone_id)
        if not stone:
            raise HTTPException(status_code=404, detail="原石不存在")
        if stone.children:
            raise HTTPException(status_code=400, detail="该原石已有子石，无法删除")
        self.db.delete(stone)
        self.db.commit()

    def slice_stone(self, stone_id: int, slice_request: StoneSliceRequest) -> List[Stone]:
        stone = self.get_stone(stone_id)
        if not stone:
            raise HTTPException(status_code=404, detail="原石不存在")
        if stone.status == StoneStatus.SLICED:
            raise HTTPException(status_code=400, detail="该原石已切片")
        if stone.type != StoneType.RAW:
            raise HTTPException(status_code=400, detail="只有主石可以切片")
        if not slice_request.children or len(slice_request.children) == 0:
            raise HTTPException(status_code=400, detail="至少需要一个子石")
        if not stone.mine_field:
            raise HTTPException(status_code=400, detail="主石场口数据异常，无法切片")

        total_children_weight = sum(child.weight for child in slice_request.children)
        if total_children_weight > stone.weight:
            raise HTTPException(status_code=400, detail="子石总重量不能超过主石重量")

        child_codes = []
        for idx, child_data in enumerate(slice_request.children, start=1):
            if child_data.weight <= 0:
                raise HTTPException(status_code=400, detail=f"第{idx}个子石重量必须大于0")
            child_code = f"{stone.code}-ST-{idx:02d}"
            if child_code in child_codes:
                raise HTTPException(status_code=400, detail=f"子石编号 {child_code} 重复")
            child_codes.append(child_code)
            if self.get_stone_by_code(child_code):
                raise HTTPException(status_code=400, detail=f"子石编号 {child_code} 已存在")

        try:
            stone.status = StoneStatus.SLICED
            created_children = []
            for idx, child_data in enumerate(slice_request.children, start=1):
                child_code = child_codes[idx-1]

                child = Stone(
                    code=child_code,
                    name=f"{stone.name or stone.code}-切片{idx}",
                    type=StoneType.SLICE,
                    status=StoneStatus.IN_STOCK,
                    mine_field=stone.mine_field,
                    weight=child_data.weight,
                    length=child_data.length,
                    width=child_data.width,
                    height=child_data.height,
                    skin_color=stone.skin_color,
                    description=child_data.description or stone.description,
                    image_url=child_data.image_url or stone.image_url,
                    warehouse_id=stone.warehouse_id,
                    parent_id=stone.id,
                    slice_order=idx,
                )
                self.db.add(child)
                created_children.append(child)

            self.db.flush()
            self.db.commit()

            for child in created_children:
                self.db.refresh(child)

            return created_children

        except HTTPException:
            self.db.rollback()
            self.db.expire_all()
            raise
        except Exception as e:
            self.db.rollback()
            self.db.expire_all()
            raise HTTPException(status_code=500, detail=f"切片失败: {str(e)}")

    def get_family_tree(self, stone_id: int, max_depth: int = 5) -> Optional[Stone]:
        stone = self.db.query(Stone).filter(Stone.id == stone_id).first()
        if not stone:
            return None

        def load_children(parent: Stone, depth: int = 0):
            if depth >= max_depth:
                return
            _ = parent.children
            for child in parent.children:
                load_children(child, depth + 1)

        load_children(stone)
        return stone

    def get_root_stone(self, stone_id: int) -> Optional[Stone]:
        stone = self.get_stone(stone_id)
        if not stone:
            return None
        current = stone
        while current.parent_id:
            current = current.parent
        return self.get_family_tree(current.id)

    def get_all_root_stones(self, max_depth: int = 5) -> List[Stone]:
        roots = self.db.query(Stone).filter(Stone.parent_id.is_(None)).all()
        for root in roots:
            self._load_children_recursive(root, max_depth, 0)
        return roots

    def _load_children_recursive(self, stone: Stone, max_depth: int = 5, current_depth: int = 0):
        if current_depth >= max_depth:
            return
        _ = stone.children
        for child in stone.children:
            self._load_children_recursive(child, max_depth, current_depth + 1)
