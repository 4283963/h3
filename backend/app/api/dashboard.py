from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.services.dashboard_service import DashboardService
from app.schemas.dashboard import CostDashboardResponse
from app.schemas.alert import AlertResponse, AlertUpdate

router = APIRouter(prefix="/api/v1/dashboard", tags=["成本看板"])


@router.get("/cost", response_model=CostDashboardResponse)
def get_cost_dashboard(db: Session = Depends(get_db)):
    service = DashboardService(db)
    return service.get_cost_dashboard()


@router.get("/alerts", response_model=List[AlertResponse])
def get_alerts(
    unread_only: bool = False,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    service = DashboardService(db)
    return service.get_alerts(unread_only=unread_only, skip=skip, limit=limit)


@router.patch("/alerts/{alert_id}/read", response_model=AlertResponse)
def mark_alert_read(alert_id: int, db: Session = Depends(get_db)):
    service = DashboardService(db)
    return service.mark_alert_read(alert_id)


@router.post("/alerts/read-all", response_model=dict)
def mark_all_alerts_read(db: Session = Depends(get_db)):
    service = DashboardService(db)
    count = service.mark_all_alerts_read()
    return {"marked_count": count}
