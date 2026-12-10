# 校园食堂菜品推荐与排队预测平台

课程：软件工程实践　｜　技术栈：Python 3.12+ / FastAPI / SQLite / 原生前端

## 项目简介

面向校园食堂场景的轻量 Web 应用：

- **菜品推荐**：按学生口味偏好 + 忌口过滤 + 评分/热度加权排序；
- **排队查询与预测**：基于历史同时段均值的 30 分钟短时预测，并按当前实际人数实时缩放；
- **订单与热度**：下单写入订单并累加菜品人气；
- **管理员上报**：手动上报排队人数，作为预测的最新状态。

## 一键启动

```bash
# 1) 安装依赖
pip install -r requirements.txt

# 2) 启动服务（自动建库并写入种子数据）
uvicorn app.main:app --host 0.0.0.0 --port 8000

# 3) 浏览器打开
# http://localhost:8000
```

Windows 可直接双击 `启动.bat`；Linux / macOS / Codespaces 执行 `bash start.sh`。

GitHub Codespaces：仓库内置 `.devcontainer/devcontainer.json`，创建 Codespace 后会自动安装依赖并转发 8000 端口，执行 `bash start.sh` 即可访问。

## 运行测试

```bash
pytest tests -q
```

测试使用独立临时数据库（`tests/conftest.py` 通过环境变量 `CANTEEN_DB` 指定），不会污染开发数据。

## 目录结构

```
canteen_platform/
├── app/
│   ├── main.py              # FastAPI 路由与静态资源
│   ├── database.py          # SQLite 建表、种子数据
│   ├── services/
│   │   ├── recommend.py     # 推荐算法
│   │   └── queue.py         # 排队预测
│   └── static/              # 前端页面（index.html / app.js / style.css）
├── tests/
│   ├── conftest.py          # 测试数据库隔离
│   └── test_api.py          # 12 个接口与业务用例测试
├── docs/
│   ├── 01_业务分析说明书.md
│   ├── 02_需求分析与用例文档.md
│   ├── 03_系统设计说明书.md
│   ├── diagrams.py          # 生成 UML 图
│   └── images/              # 用例图、活动图、架构图、类图、界面截图
├── .devcontainer/devcontainer.json
├── Dockerfile
├── requirements.txt
└── README.md
```

## 接口概览

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/health` | 健康检查 |
| GET | `/api/canteens` | 食堂列表 |
| GET | `/api/dishes?canteen_id=` | 菜品列表 |
| GET | `/api/students` | 学生列表 |
| GET | `/api/recommendations/{student_id}?top_k=5` | 个性化推荐 |
| POST | `/api/orders` | 提交订单 |
| GET | `/api/queue/{canteen_id}` | 当前排队 |
| GET | `/api/queue/{canteen_id}/forecast?horizon=30` | 排队预测 |
| POST | `/api/queue/{canteen_id}/report` | 上报排队人数 |

交互式 API 文档：`http://localhost:8000/docs`

## 容器运行

```bash
docker build -t canteen-platform .
docker run -p 8000:8000 canteen-platform
```
