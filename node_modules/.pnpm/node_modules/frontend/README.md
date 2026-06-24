## 前端（Nuxt 3）

**改代码前请先查 `docs/`**（路由、UI、实施要点与 SRS），尤其在需求不完全明确时——详见仓库 `.cursor/rules/frontend-consult-docs.mdc`。

该目录对齐 `docs/frontend/前端-技术实施要点.md` 与各关联文档的工程骨架。

### 环境

- Node `>=20`，推荐 `22`
- **pnpm**：`pnpm install`（也可在仓库根目录执行，`pnpm-workspace.yaml` 会统一安装本包）；禁止与 npm/yarn 混锁

复制 `.env.example` 为 `.env` 并按实际部署填写：

| 变量 | 说明 |
|------|------|
| `NUXT_PUBLIC_API_BASE` | 浏览器请求的 API Origin，或同源 `/api` |
| `NUXT_PUBLIC_SITE_URL` | Canonical / OG 绝对根 URL，末尾不要 `/` |

本地若遇到跨域，`nuxt.config` 可扩展 Nitro 代理 `/api`。

### npm scripts

```
pnpm dev         # http://localhost:3000 开发
pnpm build       # 生产构建（含 routeRules ISR/SWR）
pnpm preview     # 本地预览 SSR
pnpm typecheck   # `nuxt typecheck`
pnpm generate    # SSG/prerender mix
```

### 目录快照

```
app/               # App shell（app.vue）
assets/css         # Tailwind tokens + CSS 语义变量（UI 基调）
pages/             # 路由壳与占位页
layouts/           # default/me/admin (+ blank 预留表单页)
middleware/        # auth / guest / admin
composables/       # api 客户端、占位 auth、SEO
utils/             # open redirect 守卫
constants/         # 分页常量等（OpenAPI sync 后加入）
components/        # Header/Footer...
public/images/     # Hero 等静态资源（flower.svg 可从仓库根目录 `images/` 覆盖拷贝）
```

后台 **Naive UI** 暂未安装，侧边栏占位；需求稳定后按计划接入 SSR 友好的集成方式。
