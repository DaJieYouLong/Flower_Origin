# FastAPI Cloud 部署步骤 · Flower_Origin 后端

| 版本 | 0.1 |
|------|-----|
| 关联 | [部署与运维-V1.md](./部署与运维-V1.md)；[CONTRIBUTING_BACKEND](../../CONTRIBUTING_BACKEND.md)；[backend/.env.example](../../backend/.env.example) |
| 官方参考 | [FastAPI Cloud — Migrate an Existing Project](https://fastapicloud.com/docs/migrate-existing-project/) |

> **范围**：本文只覆盖 **`backend/` FastAPI API** 部署到 FastAPI Cloud。  
> **不包含**：Nuxt 前台、PostgreSQL 托管实例本身、对象存储（OSS）的选购与配置。  
> **工作目录**：除特别说明外，所有命令均在 **`backend/`** 下执行（Monorepo 根目录 **不能** 直接 `fastapi deploy`）。

---

## 0. 部署前须知

### 0.1 你会得到什么

| 组件 | FastAPI Cloud | 需自行准备 |
|------|---------------|------------|
| FastAPI 进程 | ✅ | — |
| PostgreSQL | ❌ | Neon / Supabase / Railway 等托管 PG |
| 图鉴文件持久化 | ❌（无本地盘） | 见 [待定项 TBD-OSS](../fullstack/待定项收口-V1.md)；当前 `STORAGE_BACKEND=local` 不适合 Cloud |
| Nuxt 站点 | ❌ | Vercel / Cloudflare Pages / VPS 等 |
| Alembic 迁移 | ❌ 自动执行 | 部署前在本机对云端库跑 `alembic upgrade head` |

### 0.2 项目入口（已实现）

| 项 | 值 |
|----|-----|
| 应用模块 | `backend/app/main.py` |
| ASGI 入口 | **`app.main:app`**（`create_app()` 已在模块末尾实例化） |
| 健康检查 | `GET /health`、`GET /health/ready` |
| 生产环境 | `ENVIRONMENT=production` 时 **`/docs` 关闭**（见 `app/main.py`） |

### 0.3 先决条件

- [uv](https://github.com/astral-sh/uv)（推荐）或 Python 3.12 + pip
- [FastAPI Cloud 账户](https://fastapicloud.com)
- 已可本地跑通后端（见 [CONTRIBUTING_BACKEND §2～§6](../../CONTRIBUTING_BACKEND.md)）
- 已创建 **托管 PostgreSQL**，并拿到连接串（格式见 §5）

---

## 1. 准备后端工程（一次性）

在仓库根目录打开终端：

```powershell
cd backend
```

### 1.1 安装 FastAPI Cloud CLI 依赖

将 `fastapi` 换为带 CLI 的 standard 包：

```powershell
uv remove fastapi
uv add "fastapi[standard]"
uv sync --extra dev
```

> 若使用 pip：`pip install "fastapi[standard]"` 并更新 `pyproject.toml` / `requirements.txt`。

### 1.2 指定 Python 版本

**方式 A** — 编辑 `backend/pyproject.toml`：

```toml
requires-python = ">=3.12"
```

**方式 B** — 新建 `backend/.python-version`：

```
3.12
```

### 1.3 显式配置入口

在 `backend/pyproject.toml` **末尾**追加：

```toml
[tool.fastapi]
entrypoint = "app.main:app"
```

### 1.4 创建部署忽略文件

新建 `backend/.fastapicloudignore`（不上传测试、大产物、本地图鉴）：

```gitignore
tests/
.pytest_cache/
.ruff_cache/
.mypy_cache/
__pycache__/
*.pyc
scripts/content_import/output/
/storage/
.env
.venv/
```

### 1.5 本地验证（必须通过）

确保本地 Postgres 已启动（仓库根目录）：

```powershell
cd ..   # 到 Flower_Origin 根
docker compose up -d db
cd backend
```

验证 **无需** 手写 uvicorn 路径即可启动：

```powershell
uv run fastapi dev
```

另开终端验收：

```powershell
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/health/ready
```

出现 JSON 且无报错即表示 `[tool.fastapi] entrypoint` 配置正确。按 `Ctrl+C` 停止 dev 服务。

---

## 2. 准备云端数据库

FastAPI Cloud **不提供** PostgreSQL，需先在外部建好库。

### 2.1 连接串格式

必须与本地一致，使用 **asyncpg** 驱动：

```text
postgresql+asyncpg://<用户>:<密码>@<主机>:<端口>/<数据库名>
```

示例（Neon 等托管服务会提供类似 URL，把 `postgresql://` 改为 `postgresql+asyncpg://`；**可保留** `?sslmode=require`，项目会自动转为 asyncpg 的 SSL 参数）：

```text
postgresql+asyncpg://flower:********@ep-xxx.region.aws.neon.tech/flower?sslmode=require
```

### 2.2 在本机对云端库执行迁移

**不要**把云端 `DATABASE_URL` 写进 `.env` 并提交 Git。临时用环境变量即可：

```powershell
cd backend

$env:DATABASE_URL = "postgresql+asyncpg://..."   # 你的云端连接串
uv run alembic upgrade head
```

### 2.3 导入数据（可选）

若需要与本地一致的条目与图鉴元数据：

```powershell
# 仍使用云端 DATABASE_URL
uv run python -m scripts.content_import.import_to_db --status published --refresh-existing
# 或仅种子脚本，见 CONTRIBUTING_BACKEND / 内容抓取与导入规划 §8
```

> **图鉴图片**：Cloud 上无持久 `storage/`。库内 `public_url` 若仍指向 `http://127.0.0.1:8000/media/...`，前台会 404。长期需 OSS + CDN（TBD-OSS）。

---

## 3. 登录 FastAPI Cloud

在 `backend/` 目录：

```powershell
uv run fastapi login
```

按提示在浏览器完成授权。也可在首次 `fastapi deploy` 时再登录。

---

## 4. 配置环境变量

在 **`backend/`** 使用 CLI 写入 Cloud（应用创建后会对应该 app）。

### 4.1 必填变量

```powershell
uv run fastapi cloud env set ENVIRONMENT "production"

uv run fastapi cloud env set ALLOWED_ORIGINS "https://你的前端域名.com"

uv run fastapi cloud env set SITE_BASE_URL "https://你的前端域名.com"

uv run fastapi cloud env set --secret DATABASE_URL "postgresql+asyncpg://..."

uv run fastapi cloud env set --secret JWT_SECRET "请替换为至少32字节随机字符串"
```

| 变量 | 说明 |
|------|------|
| `ENVIRONMENT` | 生产填 `production`；关闭 Swagger `/docs` |
| `DATABASE_URL` | 云端 PG，**必须** `postgresql+asyncpg://` |
| `JWT_SECRET` | 强随机，勿与本地相同 |
| `ALLOWED_ORIGINS` | 前端站点 Origin，多个用英文逗号分隔；**勿用** `*`（Cookie 鉴权） |
| `SITE_BASE_URL` | 邮件链接等用的前台根 URL |

### 4.2 建议变量（按阶段）

```powershell
uv run fastapi cloud env set MAIL_BACKEND "console"
# 生产发信再改为 smtp 并配置 SMTP_*（见 Settings 实现进度）

uv run fastapi cloud env set STORAGE_BACKEND "local"
uv run fastapi cloud env set STORAGE_LOCAL_ROOT "./storage"
uv run fastapi cloud env set STORAGE_PUBLIC_BASE_URL "https://你的API域名/media"
```

> **说明**：当前代码在 `production` 下 **不挂载** `/media` 静态目录（见 `app/main.py`）。在 OSS 未落地前，API 可读条目 JSON，但本地上传的图鉴 URL 可能不可用。staging 验证时请优先检查 JSON 字段与外链 URL。

### 4.3 敏感项

凡密钥、数据库密码一律：

```powershell
uv run fastapi cloud env set --secret 变量名 "值"
```

也可在 [FastAPI Cloud Dashboard](https://fastapicloud.com) → 应用 → **Environment Variables** 中管理。

---

## 5. 部署

```powershell
cd backend
uv run fastapi deploy
```

成功输出示例：

```text
✅ Deployment successful!
🐔 Your app is ready at https://flower-origin-xxxxx.fastapicloud.dev
```

记录该 URL，后续作为 **`NUXT_PUBLIC_API_BASE`**（末尾 **无** `/`）。

---

## 6. 部署后验收

将 `https://你的应用.fastapicloud.dev` 代入下列命令：

```powershell
curl https://你的应用.fastapicloud.dev/health
curl https://你的应用.fastapicloud.dev/health/ready
curl https://你的应用.fastapicloud.dev/api/v1/articles/demo-lian
```

| 检查 | 期望 |
|------|------|
| `/health` | 200，`{"status":"ok"}` 类响应 |
| `/health/ready` | 200；若 503，检查 `DATABASE_URL` 与迁移 |
| `/docs` | 生产环境 **404/不可用**（正常） |
| 条目 API | 200 + JSON；404 表示 slug 未入库 |

日志：Dashboard → 应用 → **Logs**。

---

## 7. 部署 Nuxt 前台（与 API 分离）

FastAPI Cloud **只托管 API**。前台在 `frontend/` 单独构建部署。

### 7.1 构建环境变量

在托管平台（Vercel / Cloudflare / 自建）配置：

```env
NUXT_PUBLIC_API_BASE=https://你的应用.fastapicloud.dev
NUXT_PUBLIC_SITE_URL=https://你的前端域名.com
```

### 7.2 本地验证联调

```powershell
cd frontend
$env:NUXT_PUBLIC_API_BASE = "https://你的应用.fastapicloud.dev"
pnpm install
pnpm dev
```

浏览器访问前台，确认列表/条目能拉到 API 数据；登录功能需 HTTPS + `ALLOWED_ORIGINS` 与 Cookie 域一致。

### 7.3 构建命令（参考）

```powershell
cd frontend
pnpm build
# 按平台发布 .output/ 或使用平台 Nuxt 预设
```

细节见 [部署与运维 §2](./部署与运维-V1.md) 拓扑与 [CONTRIBUTING_FRONTEND](../../CONTRIBUTING_FRONTEND.md)。

---

## 8. 迁移 Checklist

复制到 Issue / 笔记中逐项勾选：

```
准备
[ ] 已在 backend/ 执行 uv add "fastapi[standard]"
[ ] pyproject.toml 含 requires-python >=3.12
[ ] pyproject.toml 含 [tool.fastapi] entrypoint = "app.main:app"
[ ] 已创建 backend/.fastapicloudignore
[ ] uv run fastapi dev 本地通过

数据库
[ ] 已创建托管 PostgreSQL
[ ] 已对云端库执行 alembic upgrade head
[ ] （可选）已导入条目/图鉴元数据

Cloud 配置
[ ] fastapi login 已完成
[ ] ENVIRONMENT / DATABASE_URL / JWT_SECRET 已设置
[ ] ALLOWED_ORIGINS / SITE_BASE_URL 指向前端域名
[ ] 敏感变量均使用 --secret

部署
[ ] uv run fastapi deploy 成功
[ ] /health 与 /health/ready 正常
[ ] 前台 NUXT_PUBLIC_API_BASE 已指向 Cloud URL
[ ] 浏览器跨域与登录（若需要）已抽测
```

---

## 9. 常见问题

| 现象 | 可能原因 | 处理 |
|------|----------|------|
| 在仓库根 `fastapi deploy` 失败 | 根目录无后端 `pyproject.toml` | 必须 `cd backend` |
| `fastapi dev` 找不到 app | 未配置 entrypoint | 补 `[tool.fastapi] entrypoint` |
| `/health/ready` 503 | DB 不可达或未迁移 | 检查 `DATABASE_URL`、SSL 参数、`alembic upgrade head` |
| 前台 CORS 报错 | `ALLOWED_ORIGINS` 未含前台域 | 改为精确 HTTPS Origin，重启/重新 deploy |
| `/docs` 404 | `ENVIRONMENT=production` | 预期行为；本地用 `development` 调试 |
| 图鉴图片全挂 | URL 指向 localhost 或 Cloud 无 `/media` | 规划 OSS；见 TBD-OSS |
| Cookie 登录失败 | 跨站 HTTP、Secure、SameSite | 前后端均 HTTPS，Origin 在白名单 |

---

## 10. 后续更新部署

代码变更后，在 `backend/` 再次执行：

```powershell
uv run fastapi deploy
```

若 **仅** 变更环境变量：

```powershell
uv run fastapi cloud env set ...
# 按平台要求可能需 redeploy，以 Dashboard 说明为准
```

数据库 schema 变更时：先在本地对云端 `DATABASE_URL` 跑 `alembic upgrade head`，再 deploy API。

---

## 11. 与全站上线关系

| 文档 | 用途 |
|------|------|
| 本文 | **FastAPI Cloud 仅 API** 的操作步骤 |
| [部署与运维-V1.md](./部署与运维-V1.md) | 全站拓扑、OSS、ISR purge、CI |
| [M4-验收抽检清单-V1.md](./M4-验收抽检清单-V1.md) | 对外发布前验收 |
| [待定项收口 §2 TBD-OSS](../fullstack/待定项收口-V1.md) | 对象存储定案 |

---

## 12. 修订记录

| 版本 | 日期 | 摘要 |
|------|------|------|
| 0.1 | 2026-06-23 | 首版：Flower_Origin 后端迁移 FastAPI Cloud 分步指南 |
