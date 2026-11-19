# 附录 3：GitHub 使用记录

## 1 仓库结构

```
canteen_platform/
├── .devcontainer/devcontainer.json   # Codespaces 一键环境
├── app/                              # 后端与前端
│   ├── main.py
│   ├── database.py
│   ├── services/
│   └── static/
├── tests/                            # 单元测试
├── docs/                             # 三份阶段文档、UML 图、提示词日志
├── requirements.txt
├── Dockerfile
└── README.md
```

## 2 分支与协作约定

- `main`：可运行主分支，受保护，需 PR 合并。
- 功能分支命名：`feat/<模块>`、`docs/<章节>`、`fix/<缺陷号>`。
- 提交信息规范：`<type>(<scope>): <subject>`，type 取 feat/fix/docs/test/chore。

## 3 提交记录

本地仓库已按阶段提交，可用 `git log --oneline --graph` 查看；提交记录如下：

| 序号 | 提交信息 | 涉及内容 |
|---|---|---|
| 1 | chore: 初始化仓库与开发环境 | .gitignore、requirements.txt、Dockerfile、.devcontainer |
| 2 | docs: 业务分析说明书与业务用例/活动图 | docs/01、usecase_business、activity_flow |
| 3 | docs: 需求用例文档与系统用例图 | docs/02、usecase_system |
| 4 | docs: 系统设计说明书与类图/顺序图 | docs/03、architecture、class_diagram、seq_* |
| 5 | feat(api): 数据层与 FastAPI 接口 | app/database.py、app/main.py、app/services |
| 6 | feat(web): 单页前端与排队预测折线图 | app/static |
| 7 | test: 12 个接口测试与数据库隔离修复 | tests/、缺陷 D1/D2 修复 |
| 8 | docs: 项目实践报告与附录 | 报告、AI 贡献说明、提示词日志 |

## 4 一键复现

```bash
git clone <repo-url> && cd canteen_platform
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
pytest tests -q
```

## 5 说明

- 本仓库已在本地完成 `git init` 与分阶段提交，`git log` 可作为开发历史佐证。
- 推送到 GitHub 需使用项目组账号：`git remote add origin <url>` 后 `git push -u origin main`。
- Codespaces 创建后会自动执行 `postCreateCommand` 安装依赖并转发 8000 端口。
