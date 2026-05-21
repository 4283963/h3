from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from fastapi import HTTPException
from app.models.stone import Stone, StoneStatus, Alert, AlertType, TargetProductType
from app.models.warehouse import Warehouse
from app.schemas.dashboard import CostDashboardResponse, WarehouseValuation


class DashboardService:
    def __init__(self, db: Session):
        self.db = db

    def _estimate_value(self, stone: Stone) -> float:
        if stone.estimated_value and stone.estimated_value > 0:
            return stone.estimated_value

        base_value_per_kg = {
            "切莫": 50000,
            "后江": 80000,
            "帕敢": 60000,
            "木那": 70000,
            "会卡": 45000,
            "抹岗": 55000,
            "其他": 30000,
        }

        type_multiplier = {
            TargetProductType.RING: 2.5,
            TargetProductType.BRACELET: 3.0,
            TargetProductType.PENDANT: 1.8,
            TargetProductType.BEADS: 1.5,
            TargetProductType.CARVING: 2.0,
            TargetProductType.ROUGH: 1.0,
            TargetProductType.OTHER: 1.2,
        }

        base_price = base_value_per_kg.get(stone.mine_field.value if hasattr(stone.mine_field, 'value') else stone.mine_field, 30000)
        multiplier = type_multiplier.get(stone.target_type, 1.0) if stone.target_type else 1.0

        status_multiplier = 1.0
        if stone.status == StoneStatus.FINISHED:
            status_multiplier = 1.5
        elif stone.status == StoneStatus.PROCESSING:
            status_multiplier = 1.2
        elif stone.status == StoneStatus.SLICED:
            status_multiplier = 1.1

        return base_price * stone.weight * multiplier * status_multiplier

    def get_cost_dashboard(self) -> CostDashboardResponse:
        warehouses = self.db.query(Warehouse).all()
        warehouse_valuations: List[WarehouseValuation] = []

        total_original_value = 0.0
        total_current_value = 0.0

        for warehouse in warehouses:
            stones = self.db.query(Stone).filter(
                Stone.warehouse_id == warehouse.id,
                Stone.status.notin_([StoneStatus.SOLD, StoneStatus.SCRAPPED])
            ).all()

            original_value = 0.0
            current_value = 0.0
            processing_count = 0

            for stone in stones:
                orig_weight = stone.original_weight or stone.weight
                stone_original_value = self._estimate_value_with_weight(stone, orig_weight)
                stone_current_value = self._estimate_value(stone)

                original_value += stone_original_value
                current_value += stone_current_value

                if stone.status in [StoneStatus.PROCESSING, StoneStatus.FINISHED]:
                    processing_count += 1

            loss_amount = original_value - current_value
            loss_rate = (loss_amount / original_value) if original_value > 0 else 0

            total_original_value += original_value
            total_current_value += current_value

            warehouse_valuations.append(WarehouseValuation(
                warehouse_id=warehouse.id,
                warehouse_name=warehouse.name,
                total_stones=len(stones),
                total_weight=sum(s.weight for s in stones),
                original_value=original_value,
                current_value=current_value,
                loss_amount=loss_amount,
                loss_rate=loss_rate,
                stone_count=len(stones),
                processing_count=processing_count,
            ))

        total_loss_amount = total_original_value - total_current_value
        overall_loss_rate = (total_loss_amount / total_original_value) if total_original_value > 0 else 0

        high_loss_count = self.db.query(Stone).filter(
            Stone.loss_rate >= 0.60,
            Stone.status.notin_([StoneStatus.SOLD, StoneStatus.SCRAPPED])
        ).count()

        recent_alerts = self.db.query(Alert).filter(
            Alert.type == AlertType.HIGH_LOSS,
            Alert.is_read == False
        ).count()

        return CostDashboardResponse(
            total_original_value=total_original_value,
            total_current_value=total_current_value,
            total_loss_amount=total_loss_amount,
            overall_loss_rate=overall_loss_rate,
            warehouse_valuations=warehouse_valuations,
            high_loss_count=high_loss_count,
            recent_alerts=recent_alerts,
            last_updated=datetime.now(),
        )

    def _estimate_value_with_weight(self, stone: Stone, weight: float) -> float:
        if stone.estimated_value and stone.estimated_value > 0 and stone.original_weight:
            return stone.estimated_value * (weight / stone.original_weight)

        base_value_per_kg = {
            "切莫": 50000,
            "后江": 80000,
            "帕敢": 60000,
            "木那": 70000,
            "会卡": 45000,
            "抹岗": 55000,
            "其他": 30000,
        }

        mine_field_value = stone.mine_field.value if hasattr(stone.mine_field, 'value') else stone.mine_field
        base_price = base_value_per_kg.get(mine_field_value, 30000)

        return base_price * weight

    def get_alerts(self, unread_only: bool = False, skip: int = 0, limit: int = 100) -> List[Alert]:
        query = self.db.query(Alert)
        if unread_only:
            query = query.filter(Alert.is_read == False)
        return query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()

    def mark_alert_read(self, alert_id: int) -> Alert:
        alert = self.db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            raise HTTPException(status_code=404, detail="预警不存在")
        alert.is_read = True
        self.db.commit()
        self.db.refresh(alert)
        return alert

    def mark_all_alerts_read(self) -> int:
        count = self.db.query(Alert).filter(Alert.is_read == False).update({"is_read": True})
        self.db.commit()
        return count
