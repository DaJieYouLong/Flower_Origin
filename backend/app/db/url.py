"""Normalize DATABASE_URL for SQLAlchemy + asyncpg (Neon / libpq query params)."""

from __future__ import annotations

from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

# libpq / Neon 连接串常见参数，asyncpg.connect() 不接受
_LIBPQ_ONLY_QUERY_KEYS = frozenset({
    "channel_binding",
    "gsslib",
    "krbsrvname",
    "options",
    "service",
    "sslcert",
    "sslcompression",
    "sslcrl",
    "sslkey",
    "sslmode",
    "sslrootcert",
    "target_session_attrs",
})


def _ssl_required(value: str) -> bool:
    return value.lower() not in {"", "disable", "allow", "prefer"}


def prepare_asyncpg_url(database_url: str) -> tuple[str, dict[str, object]]:
    """
    Strip libpq-only query keys (Neon 复制串常含 sslmode、channel_binding 等)
    and map SSL requirements to asyncpg connect_args.
    Local Docker URLs without SSL params are unchanged.
    """
    split = urlsplit(database_url)
    query_pairs = parse_qsl(split.query, keep_blank_values=True)
    connect_args: dict[str, object] = {}
    kept: list[tuple[str, str]] = []

    for key, value in query_pairs:
        lowered = key.lower()
        if lowered in _LIBPQ_ONLY_QUERY_KEYS:
            if lowered == "sslmode" and _ssl_required(value):
                connect_args["ssl"] = True
            continue
        if lowered == "ssl" and value.lower() in {"1", "true", "require", "verify-full", "verify-ca"}:
            connect_args["ssl"] = True
            continue
        kept.append((key, value))

    clean = urlunsplit((split.scheme, split.netloc, split.path, urlencode(kept), split.fragment))
    return clean, connect_args
