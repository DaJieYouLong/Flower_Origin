# Flower_Origin — Backend

FastAPI + PostgreSQL 16（Async SQLAlchemy 2 + Alembic）。

详见 **[CONTRIBUTING_BACKEND.md](../CONTRIBUTING_BACKEND.md)** 与 `docs/backend/后端-技术设计说明-V1.md`。

## M0 已交付

| 能力 | 路径 |
|------|------|
| 存活探针 | `GET /health` |
| 就绪探针 | `GET /health/ready`（`SELECT 1`） |
| 公共条目详情 | `GET /api/v1/articles/{slug}`（仅 `published`） |
| 数据库迁移 | `alembic/versions/001_create_articles.py` |
| 示例数据 | `scripts/seed_m0_article.py` → `slug=demo-lian` |

## M1 已交付

| 能力 | 路径 |
|------|------|
| 注册 / 登录 / 登出 | `POST /api/v1/auth/register` · `login` · `logout` |
| 邮箱验证 / 重置密码 | `POST /api/v1/auth/verify-email` · `forgot-password` · `reset-password` |
| 当前用户 | `GET /api/v1/me` · `POST /api/v1/me/password` |
| Admin 条目 CRUD | `POST/PATCH/DELETE /api/v1/admin/articles` |
| 数据库迁移 | `002_create_users_and_user_tokens.py` |
| 管理员种子 | `scripts/seed_m1_admin.py` → `admin@example.com` |

## 快速开始

**1. 启动 Postgres（仓库根目录）**

```powershell
docker compose up -d db
```

**2. 环境变量**

```powershell
cd backend
Copy-Item .env.example .env   # 若尚未复制
```

**3. 安装依赖**

推荐 [uv](https://github.com/astral-sh/uv)：

```powershell
uv sync --extra dev
```

或使用内置 venv + pip：

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -e ".[dev]"
```

**4. 迁移、种子、运行**

```powershell
# uv
uv run alembic upgrade head
uv run python scripts/seed_m0_article.py
uv run python scripts/seed_m1_admin.py
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# 或 venv
.\.venv\Scripts\alembic upgrade head
.\.venv\Scripts\python scripts/seed_m0_article.py
.\.venv\Scripts\python scripts/seed_m1_admin.py
.\.venv\Scripts\uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**5. 验收**

```powershell
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/health/ready
curl http://127.0.0.1:8000/api/v1/articles/demo-lian
```

OpenAPI：<http://127.0.0.1:8000/docs>  
导出契约：`python scripts/export_openapi.py` → `backend/openapi.json`

**6. 测试**

```powershell
pytest
```

## 内容与图鉴批量导入

`scripts/content_import/` 提供 GBIF / 维基等多源抓取与入库（100 种种子 + 图鉴多图）。维护命令见 **[docs/ops/内容抓取与导入规划-V1.md](../docs/ops/内容抓取与导入规划-V1.md) §8** 或 [CONTRIBUTING_BACKEND §12](../CONTRIBUTING_BACKEND.md)。

```powershell
cd backend
uv run python -m scripts.content_import.pipeline
uv run python -m scripts.content_import.import_to_db --status published --download-images
uv run python -m scripts.content_import.fetch_gallery --size 6
uv run python -m scripts.content_import.sync_gallery_to_db --min-images 6
uv run python -m scripts.content_import.audit_images
```

## 目录结构

```
backend/
├── app/
│   ├── main.py
│   ├── api/v1/endpoints/
│   ├── core/
│   ├── db/
│   ├── models/
│   ├── schemas/
│   └── services/
├── alembic/
├── scripts/
├── tests/
└── pyproject.toml
```
