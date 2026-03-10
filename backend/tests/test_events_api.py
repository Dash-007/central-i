"""
Integration tests for /api/v1/events.
Uses an in-process SQLite (aiosqlite) database — no Docker required.
JSONB columns fall back to JSON on SQLite, which is fine for testing.
"""
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.database import get_db
from app.main import app
from app.models.events import Base

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture(scope="module")
async def db_engine():
    engine = create_async_engine(TEST_DB_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine):
    factory = async_sessionmaker(bind=db_engine, expire_on_commit=False)
    async with factory() as session:
        yield session


@pytest_asyncio.fixture
async def client(db_session: AsyncSession):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

MOOD_PAYLOAD = {
    "source": "mobile_journal",
    "event_type": "mood",
    "content": {"text": "Calm and present", "intensity": 0.6},
    "metadata": {"persona_hint": "integrated"},
    "confidence": 0.8,
}

THOUGHT_PAYLOAD = {
    "source": "manual_entry",
    "event_type": "thought",
    "content": {"text": "Need to plan the week"},
    "confidence": 0.5,
}


# ---------------------------------------------------------------------------
# POST /api/v1/events
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_create_event_returns_201(client: AsyncClient) -> None:
    resp = await client.post("/api/v1/events", json=MOOD_PAYLOAD)
    assert resp.status_code == 201
    data = resp.json()
    assert data["event_type"] == "mood"
    assert data["source"] == "mobile_journal"
    assert data["confidence"] == 0.8
    assert data["metadata"]["persona_hint"] == "integrated"
    assert "id" in data
    assert "created_at" in data


@pytest.mark.asyncio
async def test_create_event_defaults_metadata(client: AsyncClient) -> None:
    resp = await client.post("/api/v1/events", json=THOUGHT_PAYLOAD)
    assert resp.status_code == 201
    data = resp.json()
    assert data["metadata"]["persona_hint"] is None


@pytest.mark.asyncio
async def test_create_event_invalid_source(client: AsyncClient) -> None:
    bad = {**MOOD_PAYLOAD, "source": "telegram_bot"}
    resp = await client.post("/api/v1/events", json=bad)
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_create_event_confidence_out_of_range(client: AsyncClient) -> None:
    bad = {**MOOD_PAYLOAD, "confidence": 2.0}
    resp = await client.post("/api/v1/events", json=bad)
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# GET /api/v1/events
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_list_events_returns_list(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/events")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


@pytest.mark.asyncio
async def test_list_events_filter_by_event_type(client: AsyncClient) -> None:
    await client.post("/api/v1/events", json=MOOD_PAYLOAD)
    await client.post("/api/v1/events", json=THOUGHT_PAYLOAD)

    resp = await client.get("/api/v1/events", params={"event_type": "mood"})
    assert resp.status_code == 200
    assert all(e["event_type"] == "mood" for e in resp.json())


@pytest.mark.asyncio
async def test_list_events_filter_by_source(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/events", params={"source": "manual_entry"})
    assert resp.status_code == 200
    assert all(e["source"] == "manual_entry" for e in resp.json())


@pytest.mark.asyncio
async def test_list_events_pagination(client: AsyncClient) -> None:
    resp_all = await client.get("/api/v1/events", params={"limit": 100})
    total = len(resp_all.json())

    resp_page = await client.get("/api/v1/events", params={"limit": 1, "offset": 0})
    assert len(resp_page.json()) == min(1, total)


@pytest.mark.asyncio
async def test_list_events_invalid_filter(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/events", params={"event_type": "nonexistent"})
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# GET /api/v1/events/{id}
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_get_event_by_id(client: AsyncClient) -> None:
    create_resp = await client.post("/api/v1/events", json=MOOD_PAYLOAD)
    event_id = create_resp.json()["id"]

    resp = await client.get(f"/api/v1/events/{event_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == event_id


@pytest.mark.asyncio
async def test_get_event_not_found(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/events/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_get_event_invalid_uuid(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/events/not-a-uuid")
    assert resp.status_code == 422
