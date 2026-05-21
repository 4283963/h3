from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
from app.api import stones_router, warehouses_router, transfers_router, processing_router, dashboard_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="珠宝玉石原石 ERP 系统",
    description="针对珠宝玉石原石的垂直 ERP 系统，支持原石管理、开料切片、多仓调拨、加工损耗、成本控制",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stones_router)
app.include_router(warehouses_router)
app.include_router(transfers_router)
app.include_router(processing_router)
app.include_router(dashboard_router)


@app.get("/api/health", tags=["系统"])
def health_check():
    return {"status": "ok", "message": "系统运行正常"}
