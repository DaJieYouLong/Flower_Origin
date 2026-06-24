from app.db.url import prepare_asyncpg_url


def test_prepare_asyncpg_url_strips_sslmode_for_neon():
    raw = (
        "postgresql+asyncpg://user:pass@ep-example.us-east-1.aws.neon.tech/neondb"
        "?sslmode=require"
    )
    url, connect_args = prepare_asyncpg_url(raw)
    assert "sslmode" not in url
    assert connect_args == {"ssl": True}


def test_prepare_asyncpg_url_strips_channel_binding():
    raw = (
        "postgresql+asyncpg://user:pass@ep-example-pooler.us-east-1.aws.neon.tech/neondb"
        "?sslmode=require&channel_binding=require"
    )
    url, connect_args = prepare_asyncpg_url(raw)
    assert "sslmode" not in url
    assert "channel_binding" not in url
    assert connect_args == {"ssl": True}


def test_prepare_asyncpg_url_local_unchanged():
    raw = "postgresql+asyncpg://flower:flower@127.0.0.1:5433/flower"
    url, connect_args = prepare_asyncpg_url(raw)
    assert url == raw
    assert connect_args == {}
