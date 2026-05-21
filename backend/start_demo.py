import os
import sys

os.environ["DATABASE_URL"] = "sqlite:///./jade_erp.db"

from app.core.database import Base, engine, SessionLocal
from app.main import app
from app.models.warehouse import Warehouse
from app.models.stone import Stone, StoneType, StoneStatus, MineField, TargetProductType
from app.services.stone_service import StoneService
from app.services.processing_service import ProcessingService
from app.schemas.stone import StoneCreate, StoneSliceRequest, SliceChildCreate
from app.schemas.processing import ProcessingRecordCreate
import uvicorn

Base.metadata.create_all(bind=engine)

def init_demo_data():
    db = SessionLocal()
    try:
        if not db.query(Warehouse).count():
            warehouses = [
                {"code": "ALT", "name": "阿勒泰仓", "location": "新疆阿勒泰", "manager": "张经理", "phone": "13800138001"},
                {"code": "JY", "name": "揭阳仓", "location": "广东揭阳", "manager": "李经理", "phone": "13800138002"},
                {"code": "SH", "name": "四会仓", "location": "广东四会", "manager": "王经理", "phone": "13800138003"},
            ]
            for wh_data in warehouses:
                db.add(Warehouse(**wh_data))
            db.commit()
            print("✓ 仓库数据初始化完成")

        if not db.query(Stone).count():
            alt_wh = db.query(Warehouse).filter_by(code="ALT").first()
            jy_wh = db.query(Warehouse).filter_by(code="JY").first()
            sh_wh = db.query(Warehouse).filter_by(code="SH").first()

            stone_service = StoneService(db)

            main_stones = [
                StoneCreate(code="MAIN-001", name="大漠孤烟", mine_field=MineField.QIE_MO, weight=15.5, length=30, width=20, height=15, skin_color="黑皮", skin_feature="翻砂皮, 有松花表现", warehouse_id=alt_wh.id),
                StoneCreate(code="MAIN-002", name="翡翠明珠", mine_field=MineField.HOU_JIANG, weight=8.2, length=18, width=15, height=12, skin_color="黄皮", skin_feature="蜡皮, 种水好", warehouse_id=jy_wh.id),
                StoneCreate(code="MAIN-003", name="绿韵天成", mine_field=MineField.MU_Na, weight=12.8, length=25, width=18, height=14, skin_color="白皮", skin_feature="白盐沙, 有莽带", warehouse_id=sh_wh.id),
            ]

            for stone_data in main_stones:
                try:
                    stone = stone_service.create_stone(stone_data)

                    if stone.code == "MAIN-001":
                        slice_request = StoneSliceRequest(
                            children=[
                                SliceChildCreate(weight=4.2, length=12, width=10, height=8, description="色带集中"),
                                SliceChildCreate(weight=3.8, length=11, width=9, height=7, description="水头好"),
                                SliceChildCreate(weight=3.5, length=10, width=9, height=7, description="有裂纹"),
                            ]
                        )
                        children = stone_service.slice_stone(stone.id, slice_request)
                        print(f"✓ 主石 {stone.code} 已切片为 {len(children)} 个子石")

                        processing_service = ProcessingService(db)
                        for i, child in enumerate(children[:2]):
                            weight_after = child.weight * (0.4 if i == 0 else 0.7)
                            proc_data = ProcessingRecordCreate(
                                stone_id=child.id,
                                operator="李师傅",
                                processing_type="去皮",
                                target_type=TargetProductType.BRACELET if i == 0 else TargetProductType.PENDANT,
                                weight_before=child.weight,
                                weight_after=weight_after,
                                remarks="测试加工记录",
                            )
                            processing_service.create_processing_record(proc_data)
                            print(f"  ✓ 子石 {child.code} 已录入加工记录")

                except Exception as e:
                    print(f"创建原石 {stone_data.code} 失败: {e}")

            print("✓ 示例数据初始化完成")
    except Exception as e:
        print(f"初始化失败: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_demo_data()
    print("\n🚀 启动服务器: http://localhost:8000")
    print("📚 API 文档: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
