# Flower_Origin

设计文档位于 `docs/`。**从哪读起** → [`docs/文档索引-V1.md`](./docs/文档索引-V1.md)（⏸ §0 当前为**持续开发**；📋 上线原文 → [`附录-上线收口口径保留-V1.md`](./docs/ops/附录-上线收口口径保留-V1.md)）。**仓库里每个顶层文件夹干什么** → [`docs/project/仓库结构说明-V1.md`](./docs/project/仓库结构说明-V1.md)。**执行顺序** → [`docs/fullstack/开发实施路线图-V1.md`](./docs/fullstack/开发实施路线图-V1.md)。契约核对 → [`docs/fullstack/全栈对齐-契约矩阵-V1.md`](./docs/fullstack/全栈对齐-契约矩阵-V1.md)。当前可运行代码：

- **`frontend/`** — Nuxt 3 + Tailwind + Vue 3
- **`backend/`** — FastAPI + PostgreSQL（M0：health + 公共条目只读 API）

## 开发与构建（可在项目根目录执行）

```powershell
pnpm install          # 一次即可；会为 frontend 安装依赖
Copy-Item frontend\.env.example frontend\.env   # 按需
pnpm dev              # 等同 frontend 目录下的 dev → http://localhost:3000
```

**后端（另开终端）**：先 `docker compose up -d db`，再按 [`backend/README.md`](backend/README.md)（**uv 或 `.venv` 二选一**）、[`CONTRIBUTING_BACKEND.md`](CONTRIBUTING_BACKEND.md)；全栈三终端说明见 [`docs/project/本地开发-启动流程与性能-V1.md`](docs/project/本地开发-启动流程与性能-V1.md)。前端见 [`CONTRIBUTING_FRONTEND.md`](CONTRIBUTING_FRONTEND.md)。

也可进入 `frontend/` 后照旧执行 `pnpm install` / `pnpm dev`。根目录现在有 `package.json` 与 `pnpm-workspace.yaml`，在 **`E:\code\CURSOR\Flower_Origin` 执行 `pnpm` 不会再出现 `ERR_PNPM_NO_IMPORTER_MANIFEST`**。

单一锁文件在**仓库根**：`pnpm-lock.yaml`（子包内不再单独维护 `pnpm-lock.yaml`）。

技术约定：**改 `frontend/` 前先看 `docs/`**（SRS、路由、UI、前端实施要点、API 草稿）；详见 `.cursor/rules/frontend-consult-docs.mdc`。

学习计划（可逐项勾选 Markdown 复选框）：[`docs/fullstack/全栈知识-学习清单.md`](./docs/fullstack/全栈知识-学习清单.md)。

开发进度与会话记录见 **[开发日志.md](./开发日志.md)**。
