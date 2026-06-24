# 后端 REST API 接口设计（花卉知识网站 · V1）

| 文档版本 | 0.3 草案 |
|----------|----------|
| 服务端 | FastAPI · PostgreSQL |
| 契约形态 | **OpenAPI 3.1**（以仓库内生成的 `openapi.json` 为准；本文描述 **V1 能力范围与设计意图**） |
| 关联文档 | [SRS 花卉知识网站 V1](../product/SRS-花卉知识网站-V1.md)；[全栈对齐 · 契约矩阵](../fullstack/全栈对齐-契约矩阵-V1.md)；[数据模型概要](./数据模型-概要.md)；[前端技术实施要点](../frontend/前端-技术实施要点.md)；[前端路由与页面](../frontend/前端-路由与页面功能.md) |

---

## 1. 文档目的与边界

### 1.1 目的

本文档在后端维度约定：

- **资源划分**、HTTP 方法与路径前缀；
- **请求/响应** DTO 形态、分页与筛选参数、与其他文档一致的 **枚举与错误码约定**；
- **认证**（JWT HttpOnly Cookie）、**权限**（访客 / 用户 / 管理员）与典型 **状态码**；
- **速率限制**、幂等、ISR/缓存失效等 **横切行为**的实现要点。

前端对接时：**路径与字段名以 OpenAPI 为准**；若 OpenAPI 与本文冲突，应 **修订 OpenAPI 并同步改正文**。

### 1.2 不写什么（归属其他文稿）

| 类别 | 归属 |
|------|------|
| 产品验收条款 | **SRS** `FR-*` / `REQ-*` |
| 图鉴花期/形态的 **封闭词表全书**（逐字取值） | **SRS §7.5** |
| ER 图、索引与迁移脚本（概要） | [数据模型概要 §2 E-R 图](./数据模型-概要.md)、[后端技术设计说明](./后端-技术设计说明-V1.md) |
| 爬虫管道、数据来源白名单运维 | SRS §8、`FR-DATA-SRC-01` |
| OSS/CDN、`object_key` 公有读 vs 签名 URL **最终拓扑** | SRS **TBD-OSS** |
| FR-ENTRY-01 字数/张数/单图字节等 **具体上限数字** | **TBD-LIMITS**（实施配置化后填入 OpenAPI `maximum`/`maxItems`） |

---

## 2. 全局约定

### 2.1 Base URL 与版本

| 项 | 约定 |
|----|------|
| 前缀 | **`/api/v1`** |
| 健康检查（可不带版本） | 亦允许 **`/health`**、**`/health/ready`**（运维与 SRS **REQ-NFR-HEALTH-01**）；与网关统一即可 |
| 尾随斜杠 | **不接受**冗余 `/`（返回 **308** 归一化或 **404**，全站选一并在 OpenAPI 固定） |

### 2.2 传输与序列化

| 项 | 约定 |
|----|------|
| 协议 | **HTTPS**（生产必选） |
| 字符集 | **UTF-8** |
| Content-Type | `application/json`；文件上传 multipart 另行约定 |
| 字段命名 | **`snake_case`**（与 FastAPI/Pydantic 默认一致） |
| 布尔 / 枚举 | JSON 布尔、`null`；枚举 **服务端强校验**，非法值 **422** |
| 时间 | **ISO 8601** `date-time`，时区 **`Z`（UTC）** |
| UUID / ID | **`id`** 为 **`uuid`** 字符串 **或** `bigint`，二选一整站一致并在 OpenAPI 声明 |

### 2.3 分页（offset）

与 **FR-SEARCH-03**、列表类接口一致：

| Query | 说明 |
|--------|------|
| `page` | 从 **1** 开始；缺失视为 `1`；非法 → **规整为 `1`** 或与 OpenAPI `minimum:1` 返回 **422**（二选一，前后端对齐） |
| `page_size` | 默认 `20`，上限 `50`～`100`（TBD）；超出 → **降为上限** |

**响应体嵌套分页元数据（示例）**

```json
{
  "items": [],
  "page": 1,
  "page_size": 20,
  "total": 137,
  "has_next": true
}
```

### 2.4 排序

公共列表：`sort=` + `order=asc|desc`。允许值在实施期锁表（如 `sort=updated_at`、`sort=created_at`、`sort=relevance` 仅搜索可用）。

### 2.5 筛选与书签（browse / atlas / search）

- **结构化筛选字段**必须与 **SRS §7.5** 及 OpenAPI **`enum`** 对齐；语义（AND/OR 组合默认）在技术设计锁定一种，并在 **本条或 OpenAPI description** 写清。
- **Query 命名**须与 **[前端路由文档 §12](../frontend/前端-路由与页面功能.md)** 守恒约定一致——避免前端书签失效。

### 2.6 条目状态（`ArticleStatus`）

与 **FR-BROWSE-03** 对齐（命名可微调，须整站一致）：

| 值 | 说明 |
|----|------|
| `draft` | 草稿 |
| `pending_review` | 待审核（贡献快照） |
| `published` | 已发布（访客可读） |
| `rejected` | 已驳回 |

**访客可见**：仅 **`published`** 的条目进入公共 `GET`。Admin 与用户「自己的贡献」可走独立端点或在响应中透出允许的状态子集。

### 2.7 相关性 / 站内升级

- **`X-Request-Id`**：**响应**带出；若请求已带同源 ID 可回显，便于链路追踪。
- **关联 ID**：匿名举报、异步任务可在响应体带 **`correlation_id`**（与 **FR-ADM-07** 审计可追溯）。

---

## 3. 认证与安全模型

### 3.1 JWT + HttpOnly Cookie（REQ-MVP-AUTH-02）

| 项 | 约定 |
|----|------|
| 颁发时机 | **`POST /api/v1/auth/login`**、**`POST /api/v1/auth/register`**（可选：注册后仅发验证邮件不发 Cookie，直到首次登录——由产品定；须与 SRS 邮箱验证要求在流程上相容） |
| Cookie 名 | **`session`**（可配置常量；须写入隐私政策 REQ-LEGAL-03） |
| 属性（生产建议） | **`HttpOnly; Secure; SameSite=Lax`**；Path 通常为 **`/`** |
| 传输 | 浏览器 **`credentials: 'include'`**；CORS **`Access-Control-Allow-Credentials: true`** + **显式 Origin 白名单** |
| JWT 载荷 | `sub`（user id）、`role`、`exp`、**`ver`**（= `users.token_version`，见 [数据模型 §8.4](./数据模型-概要.md)） |

### 3.2 鉴权语义

| 访问类型 | Cookie | 备注 |
|----------|--------|------|
| 访客 | 无或无效 JWT | 仅公共读 |
| `user` | 有效 JWT，`role=user`（或等价 claim） | 收藏、笔记、贡献等 |
| `admin` | 有效 JWT，`role=admin` | Admin 路由；SRS **单人运维** |

**401 Unauthorized**：令牌缺失、过期、签名无效。**403 Forbidden**：已登录但 **权限不足**（如普通用户打 Admin）。

> **备选（第二期）**：`Authorization: Bearer`，供脚本与第三方；MVP **可不做**，避免双轨鉴权复杂度。

### 3.3 CSRF（SRS §9.2）

若以 **Cookie-only** JWT 作为主要浏览器鉴权：**写操作建议**其一：

| 策略 | 说明 |
|------|------|
| **Double Submit Cookie** | 下发可读 CSRF token，表单/`X-CSRF-Token` 校验 |
| **SameSite 严格策略 + 同源 BFF** | Nuxt Nitro 反代同源 `/api`，减少跨站携带 |

**选型在《技术设计说明》闭合**；本文要求：**所有可变资源写操作必须有明确 CSRF 或同源约束**。

### 3.4 口令与令牌

- 口令：**Argon2id** / **bcrypt**（择一）；禁止明文日志。
- 邮箱验证、重置密码 token：**哈希存库**，单次消费，**TTL**（如 24h／1h）；见 **SRS §3.2.3**。

---

## 4. 错误与速率限制

### 4.1 HTTP 状态码 — 适用范围

| 码 | 场景 |
|----|------|
| **400** | 语义错误请求体、「业务上不可执行」的参数组合 |
| **401** | 未认证或令牌失效（FR-USER-05） |
| **403** | 已认证无权 |
| **404** | 资源不存在；对已下线条目 SRS **FR-ENTRY-04** 择 **404 / 410** 全站一致 |
| **409** | 冲突（如 **`slug`** 占用、学名重复策略触发 **FR-ENTRY-03**） |
| **422** | Pydantic / 表单校验失败；见 **§4.2** |
| **429** | **REQ-MVP-AUTH-04**、REQ-NFR-PERF-02 |
| **5xx** | 服务器错误；不暴露栈信息（FR-BROWSE-04） |

### 4.2 422 Unprocessable Entity

推荐统一结构（可与 FastAPI **`ValidationError`** 映射）：

```json
{
  "detail": "validation_error",
  "errors": [
    { "loc": ["body", "phenology", "bloom_month_start"], "msg": "must be >= 1 and <= 12", "code": "value_error" }
  ]
}
```

- **字段级**：`loc` + `msg`（+ 可选 **`code`**）供前端对齐输入框。
- **`detail` 为字符串**：保留 FastAPI 默认形态亦可，但 **Admin 与人类读者**须有稳定解析路径。

### 4.3 429 Too Many Requests

- 响应可选 **`Retry-After`**（秒）。
- **`detail`** 为人类可读短文；**不提供**可被枚举的用户存在性副作用（登录/重置密码）。

---

## 5. 核心实体 DTO 摘要

> **完整字段 JSON Schema 以 OpenAPI 为准**。下列为 **SRS §7.x** 的实施投影。

### 5.1 `Phenology`（SRS §7.5.1）

| 字段 | 类型 | 说明 |
|------|------|------|
| `bloom_month_start` | `integer \| null` | 1～12 |
| `bloom_month_end` | `integer \| null` | 1～12；`start>end` **跨年** |
| `bloom_season_tags` | `string[]` | **`春`/`夏`/`秋`/`冬`/`全年`/`多季`** |

### 5.2 `Morphology`（SRS §7.5.2）

各字段：**封闭枚举**；除 **`flower_colors` 为多选 `string[]`** 外，其余键均为 **单选字符串**；允许 **`不确定`** 等 SRS 所列值。**非法组合**由服务端拒绝或降为「不参与筛选」须有明确策略（建议 **422**）。

**列表/图鉴 Query 键名**（与 JSONB 路径对齐）：见 [全栈对齐 §4.3](../fullstack/全栈对齐-契约矩阵-V1.md#43-图鉴-atlas)（`bloom_season` → `bloom_season_tags[]`，`flower_colors` 多选）。

### 5.3 `AtlasImage`

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | `uuid` |  |
| `object_key` | `string` | 存储键（REQ-MVP-STORAGE-*） |
| `public_url` | `string` | 或由前端拼 CDN 基址；**禁止**无外联许可的裸链 |
| `caption` | `string \| null` |  |
| `sort_order` | `integer` |  |
| `is_cover` | `boolean` |  |
| `width`/`height` | `integer \| null` |  |
| `mime` | `string` | MIME 白名单 |
| `source_url`/`license` | `string \| null` | REQ-CONTENT-03 |

### 5.4 `Article`（公共摘要 vs 详情）

公共列表 **`ArticleSummary`**：标题、`slug`、`cover_url`、概要、`taxonomy` 标签摘要、花期/形态 **摘要枚举**、`updated_at` 等。

公共详情 **`ArticleDetail`**：**`body_zh`（Markdown）、`care` JSON、`sources[]`、完整 `atlas_images[]`、`phenology`、`morphology`** 及 SEO 可选字段。

**M0 已实现子集**（与 `backend/app/schemas/article.py`、OpenAPI 一致）：`id`、`slug`、`title_zh`、`body_zh`、`created_at`、`updated_at`。完整字段矩阵见 [全栈对齐 §5.1](../fullstack/全栈对齐-契约矩阵-V1.md#51-articledetailget-apiv1articlesslug)。

**不返回**：内部抓取 staging 标记、非公开审稿备注。

### 5.5 `UserPublic`（`GET /me`）

示例字段：`id`、`email`（可按隐私策略局部掩蔽展示）、`email_verified`、`display_name`、`role`、`created_at`。

### 5.6 `Contribution`（条目快照）

对齐 **REQ-MVP-UGC-01**：`payload` **与条目可编辑子集同构**（整块候选快照）；`state`、`review_note`、`reviewer_id`、`created_at`。

### 5.7 `Report`

`target_type`（`article` | `note` | …）、`target_id`、`reason`（枚举）、`description`（可选短文本）、`status`。

---

## 6. 接口清单 — 运维与健康

### 6.1 `GET /health`（或 `/api/v1/health`）

- **匿名**。
- **`200`**：`{ "status": "ok" }`。

### 6.2 `GET /health/ready`

- **`200`**：PG 连通、迁移版本满足最低要求；
- **`503`**：未就绪。
- （可选）`/health/live`：进程存活。

---

## 7. 接口清单 — 认证与帐户

### 7.1 `POST /api/v1/auth/register`

**Body**：`email`、`password`。

**行为**：创建用户（未验证）；可能发送验证邮件（REQ-MVP-ACCT-01）；**口令策略**最小长度与技术设计一致。

**201**：可有 **`message`**；若立即登录则 **`Set-Cookie`**。

**429**：同一 IP/email 频次限制。

### 7.2 `POST /api/v1/auth/login`

**Body**：`email`、`password`。

**200**：**`Set-Cookie`** + `UserPublic`。

**401**：凭证错误（**笼统文案**，防枚举）。

### 7.3 `POST /api/v1/auth/logout`

**需登录**。清除或作废会话：**`Set-Cookie` 失效** Cookie；**204**。**FR-USER-04**

### 7.4 `POST /api/v1/auth/verify-email`

**Body**：`token`（一次性）。

**204** / **200**：成功后可将 `email_verified` 标记为 true（若 SRS 要求在首次贡献前——实施中间件或服务层兜底）。

### 7.5 `POST /api/v1/auth/forgot-password`

**Body**：`email`。

**202**：always（防用户枚举）。

### 7.6 `POST /api/v1/auth/reset-password`

**Body**：`token`、`new_password`。

**204**。无效 token → **400**。

---

## 8. 接口清单 — 当前用户 `/me`

### 8.1 `GET /api/v1/me`

**需登录**。返回 **`UserPublic`**；**401**。**FR-USER-05**：过期即 **401**。

### 8.2 `PATCH /api/v1/me`

**可选 V1**：`display_name` 等低风险字段。**422**/`409`。

### 8.3 `POST /api/v1/me/password`

**Body**：`old_password`、`new_password`。**FR-USER-06**

### 8.4 修改邮箱 — 两段式 FR-USER-07

| 端点 | 说明 |
|------|------|
| `POST /api/v1/me/email/change-request` | Body：`new_email`；向下家邮箱发验证链 |
| `POST /api/v1/me/email/confirm` | Body：`token`；通过后原子切换 `email` |

### 8.5 `DELETE /api/v1/me`

**帐号注销 FR-USER-08**：可按 **OTP 或邮件确认**加固；异步清理任务须有 **REQ-LEGAL-03** 策略说明响应。

---

## 9. 接口清单 — 条目（公众读）

### 9.1 `GET /api/v1/browse/articles`（**锁死 · 取代列表型 `GET /articles`**）

**匿名或登录**。仅 **`published`**。详见 [三入口重构 §7.1](../product/三入口浏览-分类重构-V1.md)。

| 参数 | 说明 |
|------|------|
| `taxon_class`, `taxon_order`, `family`, `genus` | 分类学 AND |
| `topic` | 专题 tag slug AND |
| `page` / `page_size` | §2.3 |

**200**：`PaginatedResponse[ArticleSummary]`。

### 9.1a `GET /api/v1/articles`（列表 · **弃用**）

原 browse 列表入口。**新实现不得依赖**；迁移完成后删除。详情 **`GET /articles/{slug}`** 不变。

### 9.2 `GET /api/v1/articles/{slug}`

**匿名或登录**。

**404/410**：未发布或已下线（§2.6、FR-ENTRY-04）。

**200**：`ArticleDetail`。若需 **法务免责声明**结构化字段 REQ-LEGAL-02，可返回 **`disclaimer_anchor`: true`** 或模版 ID。

### 9.3 `GET /api/v1/articles/{slug}/revisions`

**可读版本链 FR-UGC-03**。M3 起数据来源：**`contributions`（含 `payload` 快照）+ `audit_log`**；不依赖独立 `article_revisions` 表（见 [数据模型 §8.3](./数据模型-概要.md)）。建议：

- **匿名**：摘要列表（`contribution_id` / `occurred_at`、操作类型 `merge|reject|submit`）。
- **`If-Modified-Since` / `ETag`**：可选缓存。

**条目正文历史全文**是否匿名开放：须在 **法务/运营成本**选定；若仅限登录，则 **401**。

---

## 10. 接口清单 — 搜索

### 10.1 `GET /api/v1/search`

**REQ-MVP-SEARCH-01～03**：

**Query**：`q`（可空但与 **FR-SEARCH-04「无结果降级」**——空 `q` 时返回引导或 **`422`**，由产品选定）、`page`/`page_size`、**结构化筛选**：对 `phenology`、`morphology` **各字段**展开与 browse 对齐。

**排序**：`**relevance**`（默认）、`updated_at`。

**响应**：分页 + 每项 **`match_snippet`** 或 **`highlight`** 字段可选；附带 **`suggestions`**（同科同属等 FR-SEARCH-04）。

---

## 11. 接口清单 — 图鉴视图

### 11.1 `GET /api/v1/atlas/articles`

**仅 `morphology` 筛选**；**禁止** `bloom_season` / `bloom_month_*` query。默认 **`has_atlas_media=true`**。**FR-ATLAS-03**。Query 见 [全栈对齐 §4.3](../fullstack/全栈对齐-契约矩阵-V1.md#43-图鉴-atlas--get-apiv1atlasarticles)。

---

## 11.2 接口清单 — 花历

### 11.2.1 `GET /api/v1/calendar/articles`

**仅 `phenology`**：`month`（1～12）、可选 `season`。**FR-CALENDAR-01**。详见 [三入口重构 §7.3](../product/三入口浏览-分类重构-V1.md)。

**200**：`PaginatedResponse[CalendarArticleSummary]`（含 `phenology` 摘要字段）。

---

## 12. 接口清单 — 收藏与笔记 FR-USER-02～03

### 12.1 收藏

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/me/favorites` | 分页；项含 `ArticleSummary` + `favorited_at` |
| POST | `/api/v1/me/favorites` | Body：`article_id` |
| DELETE | `/api/v1/me/favorites/{article_id}` | 幂等：重复删 **204** |

**409**：条目非 `published`。

### 12.2 笔记

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/me/notes` | 可选聚合列表 |
| GET | `/api/v1/me/notes/by-article/{article_id}` | 单条私有 |
| PUT | `/api/v1/me/notes/by-article/{article_id}` | Body：`content`（Markdown/纯文本 V1）；服务端消毒 |
| DELETE | `/api/v1/me/notes/by-article/{article_id}` | |

---

## 13. 接口清单 — UGC 贡献 FR-UGC-01～02、FR-UGC-05

### 13.1 `POST /api/v1/articles/{slug}/contributions`

**需登录**；**事前邮箱已验证 REQ-MVP-ACCT-01** → **403**/`422` Business code。

**Body**：`snapshot`，结构与 Admin 条目 PATCH 的子集对齐（标题、别名、`body_zh`、`care`、`phenology`、`morphology`、图源说明等）。

**配额 FR-UGC-05**：超额 **429 / 422**。

**201**：返回 `contribution_id`，`state=pending_review`。

### 13.2 `GET /api/v1/me/contributions`

当前用户分页列表；含条目 `slug`、`state`、`reject_reason`、时间。

---

## 14. 接口清单 — 举报 FR-UGC-04

### 14.1 `POST /api/v1/reports`

**匿名或登录**（若匿名，按风控限 IP）。

**Body**：`target_type`、`target_id`、`reason`（枚举）、`description`。

**202**/`201`：**`report_id`**。频控 REQ-MVP-AUTH-04。

---

## 15. 接口清单 — 媒体上传 FR-MEDIA-01 / FR-ATLAS-01

两阶段之一 **定案**：

| 方案 | API 形状 |
|------|----------|
| **服务端接收** | `POST /api/v1/media/upload` **multipart** → 响应 `object_key`、`public_url` |
| **预签名 PUT** | `POST /api/v1/media/presign` Body：`mime`、`bytes_expected` → 客户端直传 OSS → **`POST /api/v1/media/complete`** |

**校验**：MIME、字节上限见 **[待定项 §1](../fullstack/待定项收口-V1.md)**；病毒扫描可选。**用户贡献图片**须经审核流后才挂到 **`published`** 条目。

---

## 16. 接口清单 — 通知 FR-UGC-07（可选）

至少实现 **`GET /api/v1/me/notifications`** 分页、`PATCH .../read`。**邮件**可走异步任务不入此表。

---

## 17. 接口清单 — 管理员 FR-ADM-*

以下为 **`role=admin`**；**403** 统一。

### 17.1 `GET /api/v1/admin/dashboard/summary`

条数：**条目总数、`pending_review` contributions、`open` reports**。FR-ADM-01。

### 17.2 条目 CRUD FR-ADM-02

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/admin/articles` | Body：完整 `ArticleUpsert`，可 **`status`** |
| PATCH | `/api/v1/admin/articles/{id}` | 局部更新 |
| DELETE | `/api/v1/admin/articles/{id}` | 下线/软删除，配合 FR-ENTRY-04 |
| POST | `/api/v1/admin/articles/{id}/slug` | 变更 slug；写 **301/重定向表** |

### 17.3 审核队列 FR-ADM-03、FR-UGC-06

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/admin/contributions` | `state=pending_review` |
| GET | `/api/v1/admin/contributions/{id}` | **并排比对**：`current` 与 `snapshot` |
| POST | `/api/v1/admin/contributions/{id}/approve` | 合并发布会触发展开 **FR-ADM-05** |
| POST | `/api/v1/admin/contributions/{id}/reject` | Body：`reason`（枚举 + 短文案），对齐 **FR-UGC-08** |

### 17.4 举报队列 FR-ADM-04

| GET | `/api/v1/admin/reports` |
| PATCH | `/api/v1/admin/reports/{id}` | `status`、`resolution_note` |

### 17.5 数据来源目录 FR-DATA-SRC-01（若走 API）

| CRUD | `/api/v1/admin/data-sources` | 与白名单常量表同步 |

### 17.6 缓存 / ISR 失效 FR-ADM-05

内部或受限接口例：

- **`POST /api/v1/admin/cache/purge-article`**
- **Body**：`slug` **或** `article_id`。鉴权：**Admin JWT**，可选 **`X-Webhook-Signature`**（与构建平台密钥）。

**不得在浏览器匿名调用**。**TBD-04** 收口后替换为真实 Worker URL。

- **`POST /api/v1/admin/cache/purge-home`**（扩展 **FR-HOME-03**）：首页槽位保存后失效 **`/`** ISR；Body 可为空。

### 17.7 首页策展 FR-HOME-*

| 方法 | 路径 | 说明 |
|------|------|------|
| **GET** | **`/api/v1/home/featured`** | 匿名；返回 **`HomeFeaturedSlotPublic[]`**（已启用 + 绑定条目仍 `published`）；含 **`slug`**、resolved 封面 **`cover_url`**、叙事字段 |
| **GET** | **`/api/v1/admin/home/featured`** | Admin；含 `is_enabled`、未 resolve 的 `cover_object_key` |
| **PUT** | **`/api/v1/admin/home/featured`** | Body：**整表槽位数组**（含 `sort_order`）；校验 `article_id` 存在且 `published`；写 **`audit_log`**；成功后调 purge-home |
| **POST** | **`/api/v1/admin/home/featured/preview`** | Body：与 PUT 同构 **或** 单槽草稿；响应与 **GET public** 同形，**不落库**（供 Admin 预览） |
| **POST** | **`/api/v1/media/upload`** | 复用；`context=home_cover` 写入 **`home_featured_slots.cover_object_key`** |

**`HomeFeaturedSlotPublic` 解析规则**：各 `*_zh` 为空则按 [数据模型 §4.18](./数据模型-概要.md) 回落；`cover_object_key` 空则回落条目封面。

---

## 18. 审计与 Observability FR-ADM-07

### 18.1 服务端责任

**追加写入（append-only）** 的 **`audit_log`**：对 **条目发布、slug 变迁、举报结案、审核通过/驳回、帐户封禁** 打点。不得仅依赖 API 网关日志取代。

### 18.2 可选对外查询

`GET /api/v1/admin/audit-log?page=`（强分页、强筛选），仅超级管理员或运维 IP。

---

## 19. OpenAPI 与会话演进

### 19.1 生成与 CI

| 产出 | 说明 |
|------|------|
| `openapi.json` | FastAPI **`app.openapi()`** CI 存档 |
| `types/api.generated.ts` | 前端 **[前端技术实施要点](../frontend/前端-技术实施要点.md) §4.4** |

### 19.2 破坏性变更流程

语义化版本：**`v1`** path 保持稳定；破坏性变更 **`/api/v2`** 并列窗口期。

---

## 20. 与 SRS `FR-*` 快速映射（节选）

| SRS | API 着力点 |
|-----|-------------|
| FR-BROWSE-01～04 | `GET /articles*`、错误 §4、法务字段 |
| FR-SEARCH-* | `/search`、`GET /articles` query |
| FR-ATLAS-* | `/atlas/articles`（或等价）、`/articles/{slug}` 图数组 |
| FR-ENTRY-* | Admin 条目、`slug`、`409` |
| FR-USER-* | `/auth*`、`/me`、`/me/favorites`、`/me/notes` |
| FR-UGC-* | `/contributions`、`/admin/contributions`、`/reports*` |
| FR-ADM-* | `/admin/*`、`/health`、审计、purge |

---

## 21. 修订记录

| 版本 | 日期 | 摘要 |
|------|------|------|
| 0.3 | 2026-05 | 交叉引用 [全栈对齐-契约矩阵-V1](../fullstack/全栈对齐-契约矩阵-V1.md)；修正 §5.2 `flower_colors` 表述；§5.4 标注 M0 DTO 子集 |
| 0.2 | 2026-05 | JWT **`ver`**、标签 query 与 `tags` 表对齐、版本链与数据模型 v0.4 同步 |
| 0.1 | 2026-05 | 初稿：全局约定、Cookie/JWT、错误/429、条目/搜索/图鉴/收藏笔记/贡献/举报/媒体/Admin/ISR/审计、OpenAPI 流程 |
