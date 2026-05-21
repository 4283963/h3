# 珠宝玉石原石 ERP 系统

针对珠宝玉石原石的垂直 ERP 系统，支持原石管理、开料切片、多仓调拨等核心业务。

## 技术栈

### 后端
- **Python 3.9+**
- **FastAPI** - 高性能 Web 框架
- **SQLAlchemy 2.0** - ORM 框架
- **PostgreSQL** - 关系型数据库
- **Alembic** - 数据库迁移

### 前端
- **Vue 3** - 渐进式 JavaScript 框架
- **Pinia** - 状态管理
- **Vue Router** - 路由管理
- **Tailwind CSS** - 原子化 CSS 框架
- **Lucide Vue** - 图标库

## 项目结构

```
H3/
├── backend/                    # 后端项目
│   ├── app/
│   │   ├── api/               # API 路由
│   │   │   ├── stones.py      # 原石管理接口
│   │   │   ├── warehouses.py  # 仓库管理接口
│   │   │   └── transfers.py   # 调拨管理接口
│   │   ├── models/            # 数据库模型
│   │   ├── schemas/           # Pydantic 数据模型
│   │   ├── services/          # 业务逻辑层
│   │   ├── core/              # 核心配置
│   │   └── main.py            # 应用入口
│   ├── seed_data.py           # 数据初始化脚本
│   ├── requirements.txt       # Python 依赖
│   └── .env.example           # 环境变量示例
└── frontend/                  # 前端项目
    ├── src/
    │   ├── views/             # 页面组件
    │   ├── stores/            # Pinia 状态管理
    │   ├── router/            # 路由配置
    │   ├── api/               # API 客户端
    │   ├── App.vue            # 根组件
    │   └── main.js            # 入口文件
    ├── package.json           # 前端依赖
    ├── vite.config.js         # Vite 配置
    └── tailwind.config.js     # Tailwind 配置
```

## 核心功能

### 1. 原石管理
- 原石入库：记录编号、名称、场口（切莫、后江、帕敢等）、重量、尺寸
- 皮壳特征：记录皮壳颜色、特征描述（翻砂、蜡皮、松花等）
- 图文资产：支持图片 URL 管理
- CRUD 操作：完整的增删改查功能

### 2. 开料状态机
- **核心逻辑**：点击"确认切片"时，主石状态变为"已切片"
- **原子性操作**：在数据库事务中原子性派生 N 个子石记录
- **编号规则**：子石继承主石编号，如 MAIN-001 → MAIN-001-ST-01
- **字段继承**：子石自动继承主石的场口、皮壳颜色、仓库等信息
- **重量校验**：子石总重量不能超过主石重量

### 3. 原石家族树
- 可视化展示主石与子石的层级关系
- 直观的树形结构，支持快速导航到任意原石
- 显示每个原石的状态、重量等关键信息

### 4. 多仓调拨管理
- 支持阿勒泰仓、揭阳仓、四会仓等多仓库管理
- 调拨单状态流转：待发货 → 已发货 → 运输中 → 已收货
- 自动更新原石状态和所在仓库
- 实时查询各仓库库存分布

### 5. 数据概览
- 原石总数、主石/子石数量统计
- 各仓库库存数量和重量统计
- 最近调拨记录展示
- 原石状态分布图表

## 快速开始

### 后端启动

1. 安装依赖：
```bash
cd backend
pip install -r requirements.txt
```

2. 配置环境变量：
```bash
cp .env.example .env
# 编辑 .env 文件，配置数据库连接
```

3. 创建数据库：
```sql
CREATE DATABASE jade_erp;
```

4. 启动服务：
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

5. 初始化示例数据：
```bash
python seed_data.py
```

6. 访问 API 文档：http://localhost:8000/docs

### 前端启动

1. 安装依赖：
```bash
cd frontend
npm install
```

2. 启动开发服务器：
```bash
npm run dev
```

3. 访问前端：http://localhost:3000

## API 接口

### 原石管理
- `GET /api/stones` - 获取原石列表
- `POST /api/stones` - 创建原石
- `GET /api/stones/{id}` - 获取原石详情
- `PUT /api/stones/{id}` - 更新原石
- `DELETE /api/stones/{id}` - 删除原石
- `POST /api/stones/{id}/slice` - 开料切片
- `GET /api/stones/{id}/family-tree` - 获取家族树
- `GET /api/stones/family-trees` - 获取所有家族树

### 仓库管理
- `GET /api/warehouses` - 获取仓库列表
- `POST /api/warehouses` - 创建仓库
- `GET /api/warehouses/{id}` - 获取仓库详情
- `GET /api/warehouses/{id}/inventory` - 获取仓库库存
- `GET /api/warehouses/inventories` - 获取所有仓库库存

### 调拨管理
- `GET /api/transfers` - 获取调拨列表
- `POST /api/transfers` - 创建调拨
- `PATCH /api/transfers/{id}/status` - 更新调拨状态

## 数据模型

### 原石 (Stone)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| code | String(50) | 原石编号，唯一 |
| name | String(100) | 原石名称 |
| type | Enum | 类型：主石/子石 |
| status | Enum | 状态：在库/已切片/调拨中/已售出/已报废 |
| mine_field | Enum | 场口：切莫/后江/帕敢/木那/会卡/抹岗/其他 |
| weight | Float | 重量 (kg) |
| length/width/height | Float | 尺寸 (cm) |
| skin_color | String | 皮壳颜色 |
| skin_feature | Text | 皮壳特征 |
| warehouse_id | Integer | 所在仓库 |
| parent_id | Integer | 父原石ID |
| slice_order | Integer | 切片序号 |

### 仓库 (Warehouse)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| code | String(50) | 仓库编号 |
| name | String(100) | 仓库名称 |
| location | String | 位置 |
| manager | String | 负责人 |
| phone | String | 联系电话 |

### 调拨 (Transfer)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| transfer_no | String | 调拨单号 |
| stone_id | Integer | 原石ID |
| from_warehouse_id | Integer | 调出仓库 |
| to_warehouse_id | Integer | 调入仓库 |
| status | Enum | 状态：待发货/已发货/运输中/已收货/已取消 |
| shipper | String | 物流公司 |
| tracking_no | String | 运单号 |
| shipped_at | DateTime | 发货时间 |
| received_at | DateTime | 收货时间 |

## 核心业务流程

### 原石入库流程
1. 在"原石管理"页面点击"录入原石"
2. 填写原石编号、名称、场口、重量、皮壳特征等信息
3. 选择存放仓库
4. 提交保存

### 开料切片流程
1. 在原石详情页点击"确认切片"
2. 填写每个子石的重量和尺寸信息
3. 系统自动验证子石总重量不超过主石重量
4. 确认提交后，主石状态变为"已切片"
5. 系统原子性创建所有子石记录，编号自动生成
6. 可在"家族树"页面查看完整的原石谱系

### 调拨流程
1. 在"调拨管理"页面点击"新建调拨"
2. 选择要调拨的原石、调出仓库和调入仓库
3. 填写物流信息（可选）
4. 创建调拨单，状态为"待发货"
5. 发货后更新状态为"已发货"，原石状态变为"调拨中"
6. 收货后更新状态为"已收货"，原石自动归入调入仓库

## 开发说明

### 编号规则
- 主石编号：自定义，如 MAIN-001
- 子石编号：{主石编号}-ST-{序号:02d}，如 MAIN-001-ST-01
- 调拨单号：TR-{日期}-{序号:04d}，如 TR-20240115-0001

### 状态流转
- 原石状态：在库 → 已切片（开料后）/ 调拨中（发货后）→ 在库（收货后）
- 调拨状态：待发货 → 已发货 → 运输中 → 已收货 / 已取消

## License

MIT
