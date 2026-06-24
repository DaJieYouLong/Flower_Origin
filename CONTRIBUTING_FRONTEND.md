# 前端开发贡献指南（Flower_Origin）

| 适用范围 | **`frontend/`** Nuxt 3 应用 |
| 关联文档 | [文档索引](./docs/文档索引-V1.md)；[开发实施路线图](./docs/fullstack/开发实施路线图-V1.md)；[前端路由](./docs/frontend/前端-路由与页面功能.md)；[前端实施要点](./docs/frontend/前端-技术实施要点.md) |

---

## 1. 前置条件

- **Node.js**：建议 **20 LTS**（与 `.nvmrc` / `engines` 一致）
- **pnpm**：仓库根目录 **单一锁文件** `pnpm-lock.yaml`
- **后端 M0+**：API 默认 `http://127.0.0.1:8000`（见 [CONTRIBUTING_BACKEND](./CONTRIBUTING_BACKEND.md)）

---

## 2. 安装与运行

在 **仓库根目录**：

```powershell
pnpm install
Copy-Item frontend\.env.example frontend\.env   # 首次
pnpm dev                                        # → http://localhost:3000
```

或进入 `frontend/` 执行相同命令。

### 2.1 环境变量（`frontend/.env`）

```env
NUXT_PUBLIC_API_BASE=http://127.0.0.1:8000
NUXT_PUBLIC_SITE_URL=http://localhost:3000
```

生产/staging 见 [部署与运维 §2](./docs/ops/部署与运维-V1.md)。

### 2.2 启动慢 / dev 在干什么？

见 [本地开发-启动流程与性能](./docs/project/本地开发-启动流程与性能-V1.md)（三进程关系、Nuxt 冷启动、后端 **uv / `.venv` 二选一**、可选加速）。

---

## 3. 目录速查

| 路径 | 职责 |
|------|------|
| `pages/` | 路由页面（见 [前端路由 §1.7](./docs/frontend/前端-路由与页面功能.md)） |
| `components/` | 领域 + UI 组件 |
| `composables/useApiFetch.ts` | API 请求（`credentials: 'include'`） |
| `constants/` | 策展 mock（**M2 后逐步替换为 API**） |
| `middleware/` | `auth.ts`、`admin.ts` |
| `types/` | DTO；M2 起 **`api.generated.ts`** |

细节：[前端-技术实施要点 §3](./docs/frontend/前端-技术实施要点.md)。

---

## 4. 与后端联调（M2 起）

### 4.1 生成 TypeScript 类型

在 `frontend/package.json` 增加脚本（实施 M2 时落地）：

```json
"openapi:types": "openapi-typescript http://127.0.0.1:8000/openapi.json -o types/api.generated.ts"
```

后端需先运行；生成物 **提交仓库** 或 CI 生成（团队择一，当前建议 **提交** 便于离线开发）。

### 4.2 数据拉取模式

| 页面类型 | 模式 |
|----------|------|
| `/p/:slug`、列表 | `useAsyncData` + SSR/SSG |
| `/me/*` | 客户端 `onMounted` 或 `ssr: false` |
| Admin | CSR + Naive UI |

### 4.3 Query 守恒

修改筛选 chips 时 **必须** 对照 [全栈对齐 §4](./docs/fullstack/全栈对齐-契约矩阵-V1.md)：

- Atlas：**`bloom_season`**、**`plant_habit`**（非 `season`/`habit`）
- Browse：**`tag`** = `tags.slug`

---

## 5. 常用命令

```powershell
pnpm dev              # 开发服务器
pnpm build            # 生产构建
pnpm preview          # 预览 build
pnpm lint             # 若已配置 ESLint
pnpm typecheck        # vue-tsc，若已配置
```

---

## 6. 样式与 UI

- **Tailwind** + [UI-基调与技术选型](./docs/frontend/UI-基调与技术选型.md) 语义色
- **禁止** 在业务组件硬编码 `#hex`（token 除外）
- Admin：**Naive UI**（与主站视觉可略简）

---

## 7. 测试（V1 建议）

| 类型 | 工具 | 范围 |
|------|------|------|
| 组件 | Vitest + `@vue/test-utils` | query 序列化、redirect 校验 |
| E2E | Playwright（可选 M3+） | 登录 → 浏览 → 收藏 |
| a11y | axe（CI 可选） | `/p/*`、`/search` |

首版 **不强制** 高覆盖率；M2 联调 PR 须至少 **手动验收清单**（路线图 §5.4）。

---

## 8. 当前占位说明

以下 **尚未接 API**，改 UI 时勿误以为已是正式数据：

| 区域 | 数据源 |
|------|--------|
| 首页策展卡片 | `constants/home-featured-floriography.ts` |
| Browse / Atlas 列表 | `constants/curated-catalog.ts` |
| 条目详情部分 Tab | `p/[slug].vue` 内 mock |

消除计划：[开发实施路线图 §5.3](./docs/fullstack/开发实施路线图-V1.md)。

---

## 9. 文档索引

| 文档 | 何时读 |
|------|--------|
| [文档索引-V1](./docs/文档索引-V1.md) | 入门 |
| [全栈对齐-契约矩阵-V1](./docs/fullstack/全栈对齐-契约矩阵-V1.md) | 改 API 字段 / query |
| [前端-路由与页面功能](./docs/frontend/前端-路由与页面功能.md) | 新页面 / Tab |
| [开发日志](./开发日志.md) | 当前进度 |

---

## 10. 修订记录

| 日期 | 摘要 |
|------|------|
| 2026-05 | 初版：环境、目录、联调、占位说明 |
