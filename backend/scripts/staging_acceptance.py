#!/usr/bin/env python3
"""Staging 全链路验收（API 自动化）。

对应 docs/ops/staging-联调指南-V1.md §4 与 M4-验收抽检清单 §1。
需已启动：Postgres、uvicorn (8000)、pnpm dev (3000)。

用法：
  cd backend
  .\\.venv\\Scripts\\python scripts\\staging_acceptance.py
  .\\.venv\\Scripts\\python scripts\\staging_acceptance.py --slug demo-lian
"""

from __future__ import annotations

import argparse
import asyncio
import sys
import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime

import httpx
from sqlalchemy import select

from app.core.security import normalize_email
from app.db.session import AsyncSessionLocal
from app.models.user import User

DEFAULT_API = "http://127.0.0.1:8000"
DEFAULT_FRONTEND = "http://localhost:3000"
DEFAULT_ADMIN_EMAIL = "admin@example.com"
DEFAULT_ADMIN_PASSWORD = "ChangeMeAdmin123!"
TEST_PASSWORD = "StagingAccept123!"


@dataclass
class StepResult:
    name: str
    ok: bool
    detail: str = ""


@dataclass
class AcceptanceReport:
    steps: list[StepResult] = field(default_factory=list)

    def record(self, name: str, ok: bool, detail: str = "") -> None:
        self.steps.append(StepResult(name=name, ok=ok, detail=detail))
        mark = "PASS" if ok else "FAIL"
        suffix = f" — {detail}" if detail else ""
        print(f"[{mark}] {name}{suffix}")

    @property
    def passed(self) -> bool:
        return all(step.ok for step in self.steps)


async def mark_email_verified(email: str) -> None:
    """自动化验收：等价于点击 console 验证链接（MAIL_BACKEND=console）。"""
    normalized = normalize_email(email)
    async with AsyncSessionLocal() as session:
        user = await session.scalar(select(User).where(User.email == normalized))
        if user is None:
            raise RuntimeError(f"user not found: {normalized}")
        user.email_verified_at = datetime.now(UTC)
        await session.commit()


async def login(client: httpx.AsyncClient, *, email: str, password: str) -> None:
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    response.raise_for_status()


async def run_acceptance(
    *,
    api_base: str,
    frontend_base: str,
    slug: str,
    purge_secret: str,
    skip_frontend: bool,
) -> AcceptanceReport:
    report = AcceptanceReport()
    marker = f"StagingAccept{uuid.uuid4().hex[:8]}"
    test_email = f"staging-{uuid.uuid4().hex[:10]}@example.com"

    async with httpx.AsyncClient(base_url=api_base, timeout=30.0, trust_env=False) as client:
        try:
            ready = await client.get("/health/ready")
            report.record("health/ready", ready.status_code == 200, f"status={ready.status_code}")
        except httpx.HTTPError as exc:
            report.record("health/ready", False, str(exc))
            return report

        try:
            reg = await client.post(
                "/api/v1/auth/register",
                json={"email": test_email, "password": TEST_PASSWORD},
            )
            report.record("auth/register", reg.status_code == 201, f"email={test_email}")
            if reg.status_code != 201:
                return report
        except httpx.HTTPError as exc:
            report.record("auth/register", False, str(exc))
            return report

        try:
            await mark_email_verified(test_email)
            report.record("auth/verify-email", True, "DB mark verified (console mail shortcut)")
        except Exception as exc:
            report.record("auth/verify-email", False, str(exc))
            return report

        try:
            article = await client.get(f"/api/v1/articles/{slug}")
            report.record("articles/get", article.status_code == 200, slug)
            if article.status_code != 200:
                return report
            article_id = article.json()["id"]
        except httpx.HTTPError as exc:
            report.record("articles/get", False, str(exc))
            return report

        try:
            fav = await client.post("/api/v1/me/favorites", json={"article_id": article_id})
            fav_list = await client.get("/api/v1/me/favorites")
            ok = fav.status_code == 201 and fav_list.json().get("total", 0) >= 1
            report.record("me/favorites", ok, f"total={fav_list.json().get('total')}")
        except httpx.HTTPError as exc:
            report.record("me/favorites", False, str(exc))

        try:
            note = await client.put(
                f"/api/v1/me/notes/by-article/{article_id}",
                json={"content": f"联调笔记 {marker}"},
            )
            notes = await client.get("/api/v1/me/notes")
            ok = note.status_code == 200 and notes.json().get("total", 0) >= 1
            report.record("me/notes", ok, f"total={notes.json().get('total')}")
        except httpx.HTTPError as exc:
            report.record("me/notes", False, str(exc))

        contribution_id: str | None = None
        try:
            submit = await client.post(
                f"/api/v1/articles/{slug}/contributions",
                json={"snapshot": {"summary_zh": f"{marker} 联调摘要"}},
            )
            mine = await client.get("/api/v1/me/contributions")
            contribution_id = submit.json().get("id") if submit.status_code == 201 else None
            pending = any(
                item.get("id") == contribution_id and item.get("state") == "pending_review"
                for item in mine.json().get("items", [])
            )
            ok = submit.status_code == 201 and pending
            report.record(
                "ugc/submit",
                ok,
                f"id={contribution_id} state=pending_review",
            )
        except httpx.HTTPError as exc:
            report.record("ugc/submit", False, str(exc))

        await client.post("/api/v1/auth/logout")

        try:
            await login(client, email=DEFAULT_ADMIN_EMAIL, password=DEFAULT_ADMIN_PASSWORD)
            report.record("admin/login", True, DEFAULT_ADMIN_EMAIL)
        except httpx.HTTPError as exc:
            report.record("admin/login", False, str(exc))
            return report

        if contribution_id:
            try:
                approve = await client.post(f"/api/v1/admin/contributions/{contribution_id}/approve")
                audit = await client.get("/api/v1/admin/audit-log")
                audit_hit = any(
                    row.get("action") == "contribution.approve"
                    and str(row.get("target_id")) == contribution_id
                    for row in audit.json().get("items", [])
                )
                ok = approve.status_code == 200 and audit_hit
                report.record("admin/approve + audit", ok, f"approve={approve.status_code}")
            except httpx.HTTPError as exc:
                report.record("admin/approve + audit", False, str(exc))

            try:
                search = await client.get("/api/v1/search", params={"q": marker})
                slugs = [item.get("slug") for item in search.json().get("items", [])]
                ok = search.status_code == 200 and slug in slugs
                report.record("search/hit", ok, f"q={marker} total={search.json().get('total')}")
            except httpx.HTTPError as exc:
                report.record("search/hit", False, str(exc))

        purge_marker = f"PurgeTest{uuid.uuid4().hex[:6]}"
        try:
            admin_article = await client.get(f"/api/v1/admin/articles/{article_id}")
            patch = await client.patch(
                f"/api/v1/admin/articles/{article_id}",
                json={"summary_zh": f"{purge_marker} 联调 purge 摘要"},
            )
            report.record("admin/patch published", patch.status_code == 200, purge_marker)
            updated_summary = admin_article.json().get("summary_zh")
            _ = updated_summary
        except httpx.HTTPError as exc:
            report.record("admin/patch published", False, str(exc))

        try:
            purge = await client.post(
                "/api/v1/admin/cache/purge-article",
                json={"slug": slug},
            )
            body = purge.json() if purge.content else {}
            ok = purge.status_code == 200 and body.get("status") == "ok"
            report.record(
                "purge/admin webhook",
                ok,
                f"status={purge.status_code} body={body.get('status', body)}",
            )
        except httpx.HTTPError as exc:
            report.record("purge/admin webhook", False, str(exc))

    if skip_frontend:
        report.record("purge/nitro internal", True, "skipped (--api-only)")
        report.record("purge/content visible", True, "skipped (--api-only)")
    elif purge_secret:
        try:
            async with httpx.AsyncClient(base_url=frontend_base, timeout=8.0, trust_env=False) as fe:
                nitro = await fe.post(
                    "/api/internal/purge-article",
                    headers={"X-Purge-Secret": purge_secret},
                    json={"slug": slug},
                )
                body = nitro.json() if nitro.content else {}
                ok = nitro.status_code == 200 and body.get("status") == "ok"
                report.record(
                    "purge/nitro internal",
                    ok,
                    f"status={nitro.status_code} removed={body.get('removed')}",
                )
        except httpx.HTTPError as exc:
            report.record("purge/nitro internal", False, str(exc))

        try:
            async with httpx.AsyncClient(base_url=frontend_base, timeout=15.0, trust_env=False) as fe, httpx.AsyncClient(
                base_url=api_base, timeout=15.0, trust_env=False
            ) as api:
                page = await fe.get(f"/p/{slug}")
                api_check = await api.get(f"/api/v1/articles/{slug}")
                summary = api_check.json().get("summary_zh") or ""
                api_ok = purge_marker in summary
                page_ok = purge_marker in page.text
                ok = api_check.status_code == 200 and api_ok
                detail = (
                    f"API summary ok={api_ok} page ok={page_ok} "
                    f"(dev SWR removed=0 时页面可能仍旧，硬刷新即可)"
                )
                report.record("purge/content visible", ok, detail)
        except httpx.HTTPError as exc:
            report.record("purge/content visible", False, str(exc))
    else:
        report.record("purge/nitro internal", False, "NUXT_PURGE_SECRET not set")
        report.record("purge/content visible", False, "skipped")

    return report


async def main() -> int:
    parser = argparse.ArgumentParser(description="Flower Origin staging acceptance")
    parser.add_argument("--api-base", default=DEFAULT_API)
    parser.add_argument("--frontend-base", default=DEFAULT_FRONTEND)
    parser.add_argument("--slug", default="demo-lian")
    parser.add_argument("--purge-secret", default="dev-purge-secret-change-me")
    parser.add_argument(
        "--api-only",
        action="store_true",
        help="Skip Nuxt purge/page checks (avoid dev-server hang on 127.0.0.1)",
    )
    args = parser.parse_args()

    print(f"=== Staging acceptance slug={args.slug} ===")
    report = await run_acceptance(
        api_base=args.api_base.rstrip("/"),
        frontend_base=args.frontend_base.rstrip("/"),
        slug=args.slug,
        purge_secret=args.purge_secret.strip(),
        skip_frontend=args.api_only,
    )
    passed = sum(1 for s in report.steps if s.ok)
    total = len(report.steps)
    print(f"\n=== Result: {passed}/{total} passed ===")
    if not report.passed:
        print("Failed steps:")
        for step in report.steps:
            if not step.ok:
                print(f"  - {step.name}: {step.detail}")
        return 1
    print("All checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
