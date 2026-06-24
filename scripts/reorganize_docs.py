#!/usr/bin/env python3
"""One-off: reorganize docs/ into subfolders and fix markdown links."""

from __future__ import annotations

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

DOC_MAP: dict[str, str] = {
    "SRS-花卉知识网站-V1.md": "product/SRS-花卉知识网站-V1.md",
    "后端-API接口设计-V1.md": "backend/后端-API接口设计-V1.md",
    "后端-技术设计说明-V1.md": "backend/后端-技术设计说明-V1.md",
    "数据模型-概要.md": "backend/数据模型-概要.md",
    "前端-路由与页面功能.md": "frontend/前端-路由与页面功能.md",
    "前端-技术实施要点.md": "frontend/前端-技术实施要点.md",
    "UI-基调与技术选型.md": "frontend/UI-基调与技术选型.md",
    "a11y-核心路径抽检清单-V1.md": "frontend/a11y-核心路径抽检清单-V1.md",
    "全栈对齐-契约矩阵-V1.md": "fullstack/全栈对齐-契约矩阵-V1.md",
    "待定项收口-V1.md": "fullstack/待定项收口-V1.md",
    "开发实施路线图-V1.md": "fullstack/开发实施路线图-V1.md",
    "全栈知识-学习清单.md": "fullstack/全栈知识-学习清单.md",
    "部署与运维-V1.md": "ops/部署与运维-V1.md",
    "M4-验收抽检清单-V1.md": "ops/M4-验收抽检清单-V1.md",
    "staging-联调指南-V1.md": "ops/staging-联调指南-V1.md",
    "附录-上线收口口径保留-V1.md": "ops/附录-上线收口口径保留-V1.md",
    "仓库结构说明-V1.md": "project/仓库结构说明-V1.md",
    "文档索引-V1.md": "文档索引-V1.md",
}

GLOBAL_REPLACEMENTS = [
    ("docs/frontend/assets/", "docs/frontend/assets/"),
    *[(f"docs/{name}", f"docs/{path}") for name, path in sorted(DOC_MAP.items(), key=lambda x: -len(x[0])) if name != path],
]

LINK_PATTERN = re.compile(r"\]\((\./[^)#]+|docs/[^)#]+)(\#[^)]*)?\)")


def rel_to_doc(from_file: Path, target_rel: str) -> str:
    target = DOCS / target_rel
    rel = os.path.relpath(target, from_file.parent).replace("\\", "/")
    return rel


def fix_relative_link(from_file: Path, href: str) -> str | None:
    if href.startswith("docs/"):
        rest = href.removeprefix("docs/")
        if rest in DOC_MAP.values() or rest == "文档索引-V1.md":
            return f"docs/{rest}"
        # docs/backend/foo already correct after global replace
        return None

    if not href.startswith("./"):
        return None

    path_part = href.removeprefix("./")
    if path_part.startswith("assets/frontend/"):
        if from_file.parent == DOCS / "frontend":
            return "./" + path_part.replace("assets/frontend/", "assets/", 1)
        return None

    filename = Path(path_part).name
    if filename not in DOC_MAP:
        return None

    new_href = rel_to_doc(from_file, DOC_MAP[filename])
    if path_part != filename and "/" in path_part:
        # preserve subpath only if same filename
        pass
    if not new_href.startswith("."):
        new_href = "./" + new_href
    return new_href


def patch_file(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    original = text

    for old, new in GLOBAL_REPLACEMENTS:
        text = text.replace(old, new)

    if path.suffix == ".md" and path.is_relative_to(DOCS):

        def repl(match: re.Match[str]) -> str:
            href = match.group(1)
            anchor = match.group(2) or ""
            fixed = fix_relative_link(path, href)
            if fixed is None:
                return match.group(0)
            return f"]({fixed}{anchor})"

        text = LINK_PATTERN.sub(repl, text)

    if text != original:
        path.write_text(text, encoding="utf-8")
        return True
    return False


def main() -> None:
    moves = [
        ("SRS-花卉知识网站-V1.md", "product/SRS-花卉知识网站-V1.md"),
        ("后端-API接口设计-V1.md", "backend/后端-API接口设计-V1.md"),
        ("后端-技术设计说明-V1.md", "backend/后端-技术设计说明-V1.md"),
        ("数据模型-概要.md", "backend/数据模型-概要.md"),
        ("前端-路由与页面功能.md", "frontend/前端-路由与页面功能.md"),
        ("前端-技术实施要点.md", "frontend/前端-技术实施要点.md"),
        ("UI-基调与技术选型.md", "frontend/UI-基调与技术选型.md"),
        ("a11y-核心路径抽检清单-V1.md", "frontend/a11y-核心路径抽检清单-V1.md"),
        ("全栈对齐-契约矩阵-V1.md", "fullstack/全栈对齐-契约矩阵-V1.md"),
        ("待定项收口-V1.md", "fullstack/待定项收口-V1.md"),
        ("开发实施路线图-V1.md", "fullstack/开发实施路线图-V1.md"),
        ("全栈知识-学习清单.md", "fullstack/全栈知识-学习清单.md"),
        ("部署与运维-V1.md", "ops/部署与运维-V1.md"),
        ("M4-验收抽检清单-V1.md", "ops/M4-验收抽检清单-V1.md"),
        ("staging-联调指南-V1.md", "ops/staging-联调指南-V1.md"),
        ("附录-上线收口口径保留-V1.md", "ops/附录-上线收口口径保留-V1.md"),
        ("仓库结构说明-V1.md", "project/仓库结构说明-V1.md"),
    ]

    for sub in ("product", "backend", "frontend", "fullstack", "ops", "project", "frontend/assets"):
        (DOCS / sub).mkdir(parents=True, exist_ok=True)

    assets_src = DOCS / "assets" / "frontend"
    assets_dst = DOCS / "frontend" / "assets"
    if assets_src.exists():
        for item in assets_src.iterdir():
            dest = assets_dst / item.name
            if not dest.exists():
                item.rename(dest)

    for src_name, dst_rel in moves:
        src = DOCS / src_name
        dst = DOCS / dst_rel
        if src.exists() and not dst.exists():
            src.rename(dst)

    exts = {".md", ".mdc", ".ts", ".vue", ".py"}
    skip_dirs = {"node_modules", ".git", ".venv", "__pycache__"}
    changed: list[str] = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in skip_dirs]
        for name in filenames:
            p = Path(dirpath) / name
            if p.suffix not in exts:
                continue
            if patch_file(p):
                changed.append(str(p.relative_to(ROOT)))

    print(f"Patched {len(changed)} files")
    for c in sorted(changed)[:40]:
        print(" ", c)
    if len(changed) > 40:
        print(f"  ... and {len(changed) - 40} more")


if __name__ == "__main__":
    main()
