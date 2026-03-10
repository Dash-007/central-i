from datetime import datetime, timezone
from enum import StrEnum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class EventSource(StrEnum):
    MOBILE_JOURNAL = "mobile_journal"
    WATCH_HEALTH = "watch_health"
    MANUAL_ENTRY = "manual_entry"


class EventType(StrEnum):
    THOUGHT = "thought"
    MOOD = "mood"
    BIOMETRIC = "biometric"
    HABIT = "habit"
    DESIRE = "desire"
    LOGIC_SHIFT = "logic_shift"
    PERSONA_STATE = "persona_state"
    REFLECTION = "reflection"


class EventMetadata(BaseModel):
    persona_hint: str | None = None  # "male" | "female" | "integrated"
    context: str | None = None
    location: str | None = None


class EventCreate(BaseModel):
    source: EventSource
    event_type: EventType
    content: dict[str, Any] = Field(
        ...,
        description="Free-form payload; shape varies by event_type",
    )
    metadata: EventMetadata = Field(default_factory=EventMetadata)
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="ISO8601 — defaults to ingestion time if omitted",
    )
    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Model or user confidence in this event (0.0–1.0)",
    )

    @field_validator("timestamp", mode="before")
    @classmethod
    def parse_timestamp(cls, v: Any) -> Any:
        # Accept ISO strings; Pydantic handles the rest
        return v


class EventResponse(EventCreate):
    id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}
