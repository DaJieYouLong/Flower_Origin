# 后端开发贡献指南（Flower_Origin）

| 适用范围 | **`backend/`** 内 FastAPI 服务 |
| 关联文档 | [后端技术设计说明](./docs/backend/后端-技术设计说明-V1.md)；[数据模型概要](./docs/backend/数据模型-概要.md)；[API 契约](./docs/backend/后端-API接口设计-V1.md)；[SRS](./docs/product/SRS-花卉知识网站-V1.md) |

---

## 1. 前置条件

- **Python**：建议 **3.12**（至少 3.11）
- **Docker Desktop**（或兼容引擎）：用于 **PostgreSQL 16**
- **Python 依赖管理（二选一）**：
  - **路径 A — [uv](https://github.com/astral-sh/uv)**（推荐）：Astral 出的工具，负责创建/使用虚拟环境、安装 `pyproject.toml` 依赖；命令形如 `uv sync`、`uv run uvicorn …`。**不必装 uv 也能开发。**
  - **路径 B — venv + pip**：`python -m venv .venv` + `pip install -e ".[dev]"`；命令形如 `.\.venv\Scripts\uvicorn …`（Windows）。与 [backend/README.md](./backend/README.md) 快速开始一致。

### 1.1 可选：安装 uv（Windows）

仅当想用路径 A 时需要：

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
uv --version
```

亦可 `pip install uv` 或 `winget install astral-sh.uv`。装完后在 `backend/` 执行 `uv sync --extra dev`。

---

## 2. 启动数据库（Docker Compose）

在 **仓库根目录**（含 `docker-compose.yml`）执行：

```bash
docker compose up -d db
```

默认暴露 **`localhost:5433`**（容器内仍为 5432；避免与本机已有 Postgres 占用的 5432 冲突），账号见根目录 Compose 文件内环境变量。**数据卷**命名为 `flower_pg_data`，清空库可删卷（慎用）。

校验：

```bash
docker compose ps
docker compose logs db --tail 20
```

---

## 3. 后端目录布局（Monorepo · `backend/`）

目标形态（脚手架落地后应与之一致）：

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
├── alembic.ini
├── pyproject.toml
├── tests/
└── scripts/
    └── seed_m0_article.py       # M0：插入一条 published 示例（可选）
```

更细的层级职责见 **[docs/backend/后端-技术设计说明-V1.md](./docs/backend/后端-技术设计说明-V1.md) §3**。

---

## 4. 环境变量

1. 复制模板（若尚无则自建）：
   ```powershell
   cd backend
   Copy-Item .env.example .env
   ```
2. 编辑 **`.env`**：`DATABASE_URL` 与 Compose 中的用户/库名一致。**勿提交 `.env`。**

示例（异步驱动）：

```env
DATABASE_URL=postgresql+asyncpg://flower:flower@localhost:5433/flower
ALLOWED_ORIGINS=http://localhost:3000
JWT_SECRET=replace-with-long-random-in-dev-only
JWT_COOKIE_NAME=session
ENVIRONMENT=development
```

---

## 5. 安装与运行 API

在 **`backend/`** 目录执行。完整三终端流程见 [本地开发-启动流程与性能](./docs/project/本地开发-启动流程与性能-V1.md) §2。

### 5.1 路径 A：uv

```powershell
cd backend
Copy-Item .env.example .env    # 首次
uv sync --extra dev
uv run alembic upgrade head
uv run python scripts/seed_m0_article.py    # 可选
uv run python scripts/seed_m1_admin.py      # 可选
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**日常**（DB 已起、无新迁移）：

```powershell
cd backend
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 5.2 路径 B：venv + pip（未装 uv）

```powershell
cd backend
Copy-Item .env.example .env    # 首次
python -m venv .venv
.\.venv\Scripts\pip install -e ".[dev]"
.\.venv\Scripts\alembic upgrade head
.\.venv\Scripts\python scripts/seed_m0_article.py    # 可选
.\.venv\Scripts\python scripts/seed_m1_admin.py      # 可选
.\.venv\Scripts\uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**日常**：

```powershell
cd backend
.\.venv\Scripts\uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 5.3 验收

```powershell
curl -s http://127.0.0.1:8000/health
curl -s http://127.0.0.1:8000/health/ready
curl -s http://127.0.0.1:8000/api/v1/articles/demo-lian      # slug 与种子一致时
```

OpenAPI：**<http://127.0.0.1:8000/docs>**（开发环境）。

---

## 6. Alembic 工作流（摘要）

| 用途 | 路径 A（uv） | 路径 B（venv） |
|------|--------------|----------------|
| 根据 ORM **生成**迁移（须人工复核） | `uv run alembic revision --autogenerate -m "add articles"` | `.\.venv\Scripts\alembic revision --autogenerate -m "add articles"` |
| 应用到本地库 | `uv run alembic upgrade head` | `.\.venv\Scripts\alembic upgrade head` |
| 回滚一条（慎用共享环境） | `uv run alembic downgrade -1` | `.\.venv\Scripts\alembic downgrade -1` |

**原则**：migration 脚本与 **`models`** 变更 **同一 MR**；生产执行顺序见部署文档。

---

## 7. 首里程碑定义 —— M0：`health` + `migrations` + **一条 Article**

以下视为 **Flower_Origin 后端破冰完成**：

| # | 交付 |
|---|------|
| 1 | **`docker-compose.yml`** 能提供健康 PG；文档即本 README §2 |
| 2 | **Alembic** 可运行；存在 **首条迁移**：创建 **`articles`** 表（参见 [数据模型概要](./docs/backend/数据模型-概要.md) §1） |
| 3 | **`GET /health`** → `200`，JSON `status=ok`，**不占连接池** |
| 4 | **`GET /health/ready`** → 执行 **`SELECT 1`**，失败 **503** |
| 5 | **一条 `published` 记录**（种子脚本 **或** 手工 SQL）；`slug` 建议 **`demo-lian`** |
| 6 | **`GET /api/v1/articles/{slug}`** → **200**，返回与该 slug 匹配的公共 DTO（**不露**草稿字段）；条目不存在 → **404** |

**刻意不在 M0**：用户注册/JWT、`POST` 写入、管理员路由、`pg_trgm`、OSS、purge、SMTP。

---

## 8. 后续里程碑速览（供排期）

与 [数据模型 §1.2 迁移路线](./docs/backend/数据模型-概要.md) 对齐：

| 代号 | 内容 | 主要迁移 |
|------|------|----------|
| **M1** | `users`、注册登录、JWT **`session`** + **`token_version`**、`role=admin` seed | 002 |
| **M2** | 条目扩展 JSONB、**tags**、aliases、收藏/笔记、`GET /me` | 003～007 |
| **M3** | 图鉴 images、contributions、reports、audit_log | 008～011 |
| **M4** | `pg_trgm` 搜索、可选 staging/notifications、ISR purge | 012～015 |

---

## 9. 测试与安全

```powershell
cd backend
# 路径 A
uv run pytest
# 路径 B
.\.venv\Scripts\pytest
```

**禁止**：将 `.env`、真实 `JWT_SECRET`、生产数据库 URL **提交仓库**。密钥仅 CI Secret。

---

## 10. 文档索引（后端）

| 文档 | 用途 |
|------|------|
| [数据模型概要 §4](./docs/backend/数据模型-概要.md) | **DDL 参考**、建表顺序 |
| [数据模型 §8](./docs/backend/数据模型-概要.md) | 完整性、ACID、HA、会话策略 |
| [后端技术设计说明](./docs/backend/后端-技术设计说明-V1.md) | 分层、事务、鉴权、备份 |
| [后端 API 设计](./docs/backend/后端-API接口设计-V1.md) | REST 契约 |
| [开发日志](../开发日志.md) | 进度记录 |
| [文档索引](../docs/文档索引-V1.md) | 全文档导航 |
| [开发实施路线图](../docs/fullstack/开发实施路线图-V1.md) | M1～M4 任务与验收 |
| [待定项收口](../docs/fullstack/待定项收口-V1.md) | TBD 开发默认值 |
| [内容抓取与导入规划](../docs/ops/内容抓取与导入规划-V1.md) | **批量灌库 / 图鉴多图维护命令** |

---

## 12. 内容与图鉴导入（`content_import`）

批量抓取 GBIF / 维基等开放数据并写入 `articles` + `article_images`。完整策略、字段映射与参数说明见 **[内容抓取与导入规划-V1.md](../docs/ops/内容抓取与导入规划-V1.md) §8**。

**前提**：§2 数据库已起；§5 已 `alembic upgrade head`。

### 12.1 首次灌库（文本 + 图鉴）

```powershell
cd backend
uv run python -m scripts.content_import.pipeline
uv run python -m scripts.content_import.import_to_db --status published --download-images
uv run python -m scripts.content_import.fetch_gallery --size 6
uv run python -m scripts.content_import.sync_gallery_to_db --min-images 6
uv run python -m scripts.content_import.audit_images
```

### 12.2 日常维护

```powershell
cd backend
uv run python -m scripts.content_import.audit_images
uv run python -m scripts.content_import.list_placeholder_covers
uv run python -m scripts.content_import.sync_gallery_to_db --placeholders-only
uv run python -m scripts.content_import.sync_gallery_to_db --thin-only --min-images 6
```

按 `slug` 已存在则 **跳过正文**（不覆盖人工修订）；图鉴同步默认跳过已有 ≥4 张真实图的条目，需 **`--force`** 才覆盖。

---

## 13. 备份与恢复（REQ-NFR-BAK-01）

### 13.1 本地开发

```powershell
# 逻辑备份（在仓库根目录，需本机有 pg_dump 或使用 docker exec）
docker exec flower_origin_db pg_dump -U flower -d flower -Fc -f /tmp/flower_dev.dump
docker cp flower_origin_db:/tmp/flower_dev.dump ./backups/flower_dev.dump
```

恢复（**会覆盖当前库**，慎用）：

```powershell
docker exec -i flower_origin_db pg_restore -U flower -d flower --clean --if-exists < ./backups/flower_dev.dump
```

### 13.2 生产建议

- 托管 PostgreSQL **自动日备** + 按需 **PITR**
- 备份范围：**PG 业务库**；对象存储 **桶版本/跨区域** 与 PG 分开策略
- **重大发布前**：恢复到临时实例，执行 `alembic current` 与冒烟 `GET /health/ready`

RPO/RTO 目标与演练频次写入运维 Runbook（单人站建议：**RPO ≤ 24h**，每年至少 **1 次**恢复演练）。

---

## 14. 修订记录

| 日期 | 摘要 |
|------|------|
| 2026-06 | §12 `content_import` 灌库与图鉴维护命令；§10 文档索引补链 |
| 2026-05-25 | §1 uv/venv 二选一；§5 双路径 PowerShell；§6 Alembic / §9 pytest 对照表 |
| 2026-05 | 迁移路线与 M1～M4 对齐；§10 文档索引；§11 备份/恢复 |
| 2026-05 | 初版：`backend/` 布局、`docker-compose` PG、`.env.example`、M0 里程碑、Alembic/uv 工作流 |
