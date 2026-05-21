from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.warehouse import Warehouse
from app.models.stone import Stone, StoneType, StoneStatus, MineField


def seed_warehouses(db: Session):
    warehouses = [
        {"code": "ALT", "name": "阿勒泰仓", "location": "新疆阿勒泰", "manager": "张经理", "phone": "13800138001"},
        {"code": "JY", "name": "揭阳仓", "location": "广东揭阳", "manager": "李经理", "phone": "13800138002"},
        {"code": "SH", "name": "四会仓", "location": "广东四会", "manager": "王经理", "phone": "13800138003"},
    ]
    for wh_data in warehouses:
        if not db.query(Warehouse).filter_by(code=wh_data["code"]).first():
            db.add(Warehouse(**wh_data))
    db.commit()
    print("仓库数据初始化完成")


def seed_stones(db: Session):
    alt_wh = db.query(Warehouse).filter_by(code="ALT").first()
    jy_wh = db.query(Warehouse).filter_by(code="JY").first()
    sh_wh = db.query(Warehouse).filter_by(code="SH").first()

    sample_stones = [
        {
            "code": "MAIN-001", "name": "大漠孤烟", "mine_field": MineField.QIE_MO,
            "weight": 15.5, "length": 30, "width": 20, "height": 15,
            "skin_color": "黑皮", "skin_feature": "翻砂皮, 有松花表现",
            "warehouse_id": alt_wh.id if alt_wh else None
        },
        {
            "code": "MAIN-002", "name": "翡翠明珠", "mine_field": MineField.HOU_JIANG,
            "weight": 8.2, "length": 18, "width": 15, "height": 12,
            "skin_color": "黄皮", "skin_feature": "蜡皮, 种水好",
            "warehouse_id": jy_wh.id if jy_wh else None
        },
        {
            "code": "MAIN-003", "name": "绿韵天成", "mine_field": MineField.MU_Na,
            "weight": 12.8, "length": 25, "width": 18, "height": 14,
            "skin_color": "白皮", "skin_feature": "白盐沙, 有莽带",
            "warehouse_id": sh_wh.id if sh_wh else None
        },
    ]
    for stone_data in sample_stones:
        if not db.query(Stone).filter_by(code=stone_data["code"]).first():
            db.add(Stone(**stone_data))
    db.commit()
    print("原石数据初始化完成")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        seed_warehouses(db)
        seed_stones(db)
        print("数据初始化完成！")
    except Exception as e:
        print(f"数据初始化失败: {e}")
        db.rollback()
    finally:
        db.close()
