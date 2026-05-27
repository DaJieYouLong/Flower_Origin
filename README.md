# Flower_Origin

设计文档位于 `docs/`。**从哪读起** → [`docs/文档索引-V1.md`](./docs/文档索引-V1.md)。**仓库里每个顶层文件夹干什么** → [`docs/仓库结构说明-V1.md`](./docs/仓库结构说明-V1.md)。**执行顺序** → [`docs/开发实施路线图-V1.md`](./docs/开发实施路线图-V1.md)。契约核对 → [`docs/全栈对齐-契约矩阵-V1.md`](./docs/全栈对齐-契约矩阵-V1.md)。当前可运行代码：

- **`frontend/`** — Nuxt 3 + Tailwind + Vue 3
- **`backend/`** — FastAPI + PostgreSQL（M0：health + 公共条目只读 API）

## 开发与构建（可在项目根目录执行）

```powershell
pnpm install          # 一次即可；会为 frontend 安装依赖
Copy-Item frontend\.env.example frontend\.env   # 按需
pnpm dev              # 等同 frontend 目录下的 dev → http://localhost:3000
```

**后端（另开终端）**：先 `docker compose up -d db`，再见 [`backend/README.md`](backend/README.md)、[`CONTRIBUTING_BACKEND.md`](CONTRIBUTING_BACKEND.md)、[`CONTRIBUTING_FRONTEND.md`](CONTRIBUTING_FRONTEND.md)。

也可进入 `frontend/` 后照旧执行 `pnpm install` / `pnpm dev`。根目录现在有 `package.json` 与 `pnpm-workspace.yaml`，在 **`E:\code\CURSOR\Flower_Origin` 执行 `pnpm` 不会再出现 `ERR_PNPM_NO_IMPORTER_MANIFEST`**。

单一锁文件在**仓库根**：`pnpm-lock.yaml`（子包内不再单独维护 `pnpm-lock.yaml`）。

技术约定：**改 `frontend/` 前先看 `docs/`**（SRS、路由、UI、前端实施要点、API 草稿）；详见 `.cursor/rules/frontend-consult-docs.mdc`。

学习计划（可逐项勾选 Markdown 复选框）：[`docs/全栈知识-学习清单.md`](./docs/全栈知识-学习清单.md)。

开发进度与会话记录见 **[开发日志.md](./开发日志.md)**。
