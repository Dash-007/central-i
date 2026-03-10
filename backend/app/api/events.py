import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.events import Event
from app.schemas.events import EventCreate, EventMetadata, EventResponse, EventSource, EventType

router = APIRouter(prefix="/api/v1/events", tags=["events"])

Db = Annotated[AsyncSession, Depends(get_db)]


def _row_to_response(row: Event) -> EventResponse:
    """Map an ORM row to EventResponse, converting the metadata dict back to EventMetadata."""
    return EventResponse(
        id=row.id,
        source=row.source,
        event_type=row.event_type,
        content=row.content,
        metadata=EventMetadata(**(row.metadata_ or {})),
        timestamp=row.timestamp,
        confidence=row.confidence,
        created_at=row.created_at,
    )


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(payload: EventCreate, db: Db) -> EventResponse:
    row = Event(
        source=payload.source,
        event_type=payload.event_type,
        content=payload.content,
        metadata_=payload.metadata.model_dump(exclude_none=True),
        timestamp=payload.timestamp,
        confidence=payload.confidence,
    )
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return _row_to_response(row)


@router.get("", response_model=list[EventResponse])
async def list_events(
    db: Db,
    event_type: EventType | None = Query(default=None),
    source: EventSource | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[EventResponse]:
    stmt = select(Event).order_by(Event.timestamp.desc()).limit(limit).offset(offset)
    if event_type is not None:
        stmt = stmt.where(Event.event_type == event_type)
    if source is not None:
        stmt = stmt.where(Event.source == source)
    result = await db.execute(stmt)
    return [_row_to_response(row) for row in result.scalars().all()]


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(event_id: uuid.UUID, db: Db) -> EventResponse:
    row = await db.get(Event, event_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    return _row_to_response(row)
