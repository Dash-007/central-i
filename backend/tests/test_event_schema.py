from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.schemas.events import EventCreate, EventMetadata, EventResponse, EventSource, EventType


def _base_payload(**overrides) -> dict:
    return {
        "source": EventSource.MOBILE_JOURNAL,
        "event_type": EventType.MOOD,
        "content": {"text": "Feeling focused", "intensity": 0.8},
        **overrides,
    }


def test_event_create_defaults() -> None:
    event = EventCreate(**_base_payload())
    assert event.confidence == 0.0
    assert event.metadata.persona_hint is None
    assert isinstance(event.timestamp, datetime)


def test_event_create_full() -> None:
    event = EventCreate(
        source=EventSource.WATCH_HEALTH,
        event_type=EventType.BIOMETRIC,
        content={"heart_rate": 72, "hrv": 45.2},
        metadata=EventMetadata(persona_hint="male", context="post-workout", location="gym"),
        timestamp=datetime(2026, 3, 9, 10, 0, 0, tzinfo=timezone.utc),
        confidence=0.95,
    )
    assert event.source == "watch_health"
    assert event.confidence == 0.95
    assert event.metadata.context == "post-workout"


def test_confidence_bounds() -> None:
    with pytest.raises(ValidationError):
        EventCreate(**_base_payload(confidence=1.5))
    with pytest.raises(ValidationError):
        EventCreate(**_base_payload(confidence=-0.1))


def test_invalid_source() -> None:
    with pytest.raises(ValidationError):
        EventCreate(**_base_payload(source="unknown_source"))


def test_invalid_event_type() -> None:
    with pytest.raises(ValidationError):
        EventCreate(**_base_payload(event_type="bad_type"))


def test_event_response_requires_id_and_created_at() -> None:
    import uuid
    payload = _base_payload()
    payload.update(
        id=uuid.uuid4(),
        created_at=datetime.now(tz=timezone.utc),
    )
    response = EventResponse(**payload)
    assert isinstance(response.id, uuid.UUID)
    assert isinstance(response.created_at, datetime)


def test_all_event_types_valid() -> None:
    for et in EventType:
        event = EventCreate(**_base_payload(event_type=et))
        assert event.event_type == et


def test_all_sources_valid() -> None:
    for src in EventSource:
        event = EventCreate(**_base_payload(source=src))
        assert event.source == src
