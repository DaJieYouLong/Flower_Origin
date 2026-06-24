# Staging 联调指南 V1

| 文档版本 | 0.1 |
|----------|-----|
| 定位 | **staging / 本地同构联调** 的操作手册：环境变量、启动顺序、全链路步骤、purge 验收 |
| **⏸ 当前阶段** | 日常开发以本地 `development` 为主；**本文步骤未删**，需要验证 purge / 预发布时再执行 |
| 关联 | [M4-验收抽检清单](./M4-验收抽检清单-V1.md) · [待定项 §4 ISR](../fullstack/待定项收口-V1.md) · [部署与运维 §5](./部署与运维-V1.md) |

---

## 1. 两种联调模式

| 模式 | 适用 | 说明 |
|------|------|------|
| **A. 本地同构** | 开发机快速验收 purge | `ENVIRONMENT=staging` + 前后端 `.env` 配齐 secret；Nuxt 与 API 同机 |
| **B. 真实 staging** | 上线前 ⏸ *当前延后* | HTTPS 域名、Cookie `Secure`、可选 Cloudflare CDN |

下文步骤 **A/B 通用**；域名与 Cookie 差异见 §2。

---

## 2. 环境变量对照表

### 2.1 后端 `backend/.env`

| 变量 | development（默认） | staging / 本地同构 | production |
|------|---------------------|-------------------|------------|
| `ENVIRONMENT` | `development` | **`staging`** | `production` |
| `DATABASE_URL` | `...@127.0.0.1:5433/flower` | 托管或本地 PG | 托管 PG |
| `ALLOWED_ORIGINS` | `http://localhost:3000,...` | **`https://staging.example.com`**（或本地 URL） | 生产前台域 |
| `SITE_BASE_URL` | `http://127.0.0.1:3000` | **`https://staging.example.com`** | 生产前台域 |
| `JWT_SECRET` | 本地随机 | **≥32 字符强随机** | 强随机 + 轮换 |
| `MAIL_BACKEND` | `console` | `smtp` 或 `console` | `smtp` |
| `PURGE_WEBHOOK_SECRET` | 留空 → purge **501** | **必填**（与前端一致） | 必填 |
| `PURGE_WEBHOOK_URL` | 留空 → 默认 `{SITE_BASE_URL}/api/internal/purge-article` | 同左或显式写 Nitro 内网 URL | 同左 |
| `PURGE_FORCE_IN_DEV` | `false` | 本地测 purge 时可 `true`（`ENVIRONMENT=development` 时） | 不用 |
| `CLOUDFLARE_ZONE_ID` | 留空 | 可选 | 推荐（CDN 层） |
| `CLOUDFLARE_API_TOKEN` | 留空 | 可选（需 `Cache Purge` 权限） | 推荐 |

**purge 生效条件（后端）**

- Nitro webhook：`PURGE_WEBHOOK_SECRET` 非空，且（`ENVIRONMENT≠development` **或** `PURGE_FORCE_IN_DEV=true`）
- Cloudflare：仅 `CLOUDFLARE_ZONE_ID` + `CLOUDFLARE_API_TOKEN` 即可（可与 webhook 并存）
- 二者都未配 → `POST /admin/cache/purge-article` 返回 **501**

### 2.2 前端 `frontend/.env`

| 变量 | development | staging | 说明 |
|------|-------------|---------|------|
| `NUXT_PUBLIC_API_BASE` | `http://localhost:8000` | `https://api.staging.example` | API 原点，**无尾部 `/`** |
| `NUXT_PUBLIC_SITE_URL` | `http://localhost:3000` | `https://staging.example.com` | canonical / sitemap / OG |
| `NUXT_PUBLIC_ROBOTS_NOINDEX` | 不设或 `false` | **`true`**（推荐） | staging 全站 `Disallow` |
| `NUXT_PURGE_SECRET` | 留空 | **与 `PURGE_WEBHOOK_SECRET` 相同** | Nitro 内部端点校验 |

### 2.3 本地同构 purge 最小示例

**backend/.env**

```env
ENVIRONMENT=staging
SITE_BASE_URL=http://127.0.0.1:3000
ALLOWED_ORIGINS=http://127.0.0.1:3000,http://localhost:3000
PURGE_WEBHOOK_SECRET=dev-purge-secret-change-me
# PURGE_WEBHOOK_URL=   # 留空则用 SITE_BASE_URL + /api/internal/purge-article
```

**frontend/.env**

```env
NUXT_PUBLIC_API_BASE=http://127.0.0.1:8000
NUXT_PUBLIC_SITE_URL=http://127.0.0.1:3000
NUXT_PURGE_SECRET=dev-purge-secret-change-me
```

> 若保持 `ENVIRONMENT=development`，须额外设 `PURGE_FORCE_IN_DEV=true` 才会走 webhook。

---

## 3. 启动与初始化

```powershell
# 1. 数据库
docker compose up -d db

# 2. 迁移 + 种子（仓库根目录起）
cd backend
.\.venv\Scripts\alembic upgrade head
.\.venv\Scripts\python scripts\seed_m1_admin.py
.\.venv\Scripts\python scripts\seed_m2_browse.py
.\.venv\Scripts\python scripts\seed_m3_media.py

# 3. API
.\.venv\Scripts\uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# 4. 前端（新终端，仓库根目录）
pnpm dev
```

确认：

- `GET http://127.0.0.1:8000/health/ready` → 200
- `GET http://127.0.0.1:3000/robots.txt` → 有 `Sitemap:` 行

---

## 4. 全链路联调步骤（对应验收清单 §1）

以下用种子条目 **`demo-lian`**（可换成任意已发布 slug）。

### 4.1 注册与个性化

1. 打开 `http://127.0.0.1:3000/register` 注册新用户
2. 开发环境：在后端控制台找验证链接，或 `MAIL_BACKEND=console` 输出
3. 登录后访问 `/me/favorites`，收藏 `demo-lian`
4. 打开 `/p/demo-lian` →「我的笔记」写一条私有笔记

**预期**：`/me/favorites`、`/me/notes` 可见数据。

### 4.2 UGC 贡献 → 审核

1. 登录用户打开 `/p/demo-lian/contribute`，修改摘要或正文片段后提交
2. `/me/contributions` 状态 **pending**
3. Admin 登录（`seed_m1_admin.py` 账号）→ `/admin/reviews` → **通过**
4. `/admin/audit` 可见 `contribution.approve` 记录

**预期**：条目页内容与 `/search?q=莲`（或你写入的关键词）能命中。

### 4.3 Admin 直接改条目

1. `/admin/articles` 选中条目 → PATCH 修改 `summary_zh` → 保存
2. 若状态为 **published**，后端会 **自动 purge**（见 §5）

---

## 5. Purge 联调（FR-ADM-05）

### 5.1 手动 purge

1. Admin `/admin/articles` → 已发布条目 → **刷新前台缓存**
2. 浏览器 Network：`POST /api/v1/admin/cache/purge-article`
   - 已配置：**200**，`status: "ok"`
   - 未配置：**501**，`message: "purge_not_configured"`

### 5.2 自动 purge（发布 / approve 后）

触发点（任一即可测）：

- Admin PATCH 保存 **published** 条目
- Admin 创建 **published** 条目
- Admin approve 贡献
- Admin 下线已发布条目

后端日志应出现 `ISR purge webhook ok` 或 `Cloudflare purge ok`。

### 5.3 验证前台 ≤5 分钟可见

1. 记下当前 `/p/demo-lian` 页脚或摘要文案
2. Admin 改 `summary_zh` 为明显新文案（如「联调测试 2026-05-26」）并保存
3. **硬刷新**或无痕窗口打开 `/p/demo-lian`
4. 若仍见旧内容：等最多 **300s**（`routeRules swr: 300`），再刷新

**通过标准**：purge 200 后，通常 **秒级** 可见；最坏不超过 5 分钟。

### 5.4 直接测 Nitro 内部端点

```powershell
curl -X POST http://127.0.0.1:3000/api/internal/purge-article `
  -H "Content-Type: application/json" `
  -H "X-Purge-Secret: dev-purge-secret-change-me" `
  -d "{\"slug\":\"demo-lian\"}"
```

**预期**：`{"status":"ok","path":"/p/demo-lian","removed":...}`  
**401**：`NUXT_PURGE_SECRET` 与 header 不一致。

---

## 6. 性能冒烟（可选）

```powershell
cd backend
.\.venv\Scripts\python scripts\smoke_perf.py --base-url http://127.0.0.1:8000 --slug demo-lian
```

对照 [待定项 §9](../fullstack/待定项收口-V1.md) P95 目标写入 [M4-验收抽检清单](./M4-验收抽检清单-V1.md) §4。

---

## 7. 常见问题

| 现象 | 排查 |
|------|------|
| purge 始终 501 | `PURGE_WEBHOOK_SECRET` 是否为空；`ENVIRONMENT=development` 且未设 `PURGE_FORCE_IN_DEV` |
| purge 502 | Nuxt 未启动；`PURGE_WEBHOOK_URL` 错误；防火墙拦内网 |
| Nitro 401 | `NUXT_PURGE_SECRET` ≠ `PURGE_WEBHOOK_SECRET` |
| 前台仍旧内容 | purge 成功但浏览器缓存 → 无痕；或等 swr 300s；Cloudflare 需额外配 CF purge |
| Nuxt 只监听 `localhost` | Windows 下 **`127.0.0.1:3000` 可能无响应**；`SITE_BASE_URL` / 脚本请用 `http://localhost:3000` |
| purge 502 / 超时 | Nuxt 未启动；`PURGE_WEBHOOK_URL` 错误；**Windows 系统代理**导致 httpx 访问 localhost 失败（已用 `trust_env=False` 规避） |
| CORS / Cookie 失败 | `ALLOWED_ORIGINS` 须含前台精确 origin；staging 用 HTTPS 时 Cookie 需 `Secure` |
| 搜索搜不到 | 是否执行迁移 014；Admin 保存后 `search_document` 是否更新 |

---

## 8. 真实 staging 额外检查

- [ ] `NUXT_PUBLIC_ROBOTS_NOINDEX=true`
- [ ] API 与前台 **HTTPS**；`ALLOWED_ORIGINS` / `SITE_BASE_URL` 为 staging 域
- [ ] 可选：`CLOUDFLARE_*` 与 Cloudflare 控制台 Purge 日志
- [ ] 跑完 [M4-验收抽检清单](./M4-验收抽检清单-V1.md) 并勾选

---

## 9. 修订记录

| 版本 | 日期 | 摘要 |
|------|------|------|
| 0.1 | 2026-05-26 | 首版：环境对照、全链路、purge 验收 |
