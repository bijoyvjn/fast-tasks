from datetime import datetime, timezone
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator
from app.schemas.user import StrippedStr


# 1. StrEnum: matches our PostgreSQL CHECK constraint ('OPEN', 'IN_PROGRESS', 'DONE')
class TodoStatus(StrEnum):
    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


# 2. Discriminated Union Options (Nested Models)
class EmailReminder(BaseModel):
    channel: Literal["email"]
    to_email: StrippedStr
    minutes_before: int = Field(default=30, ge=5, le=1440)


class WebhookReminder(BaseModel):
    channel: Literal["webhook"]
    url: HttpUrl
    retry_count: int = Field(default=3, ge=0, le=5)


ReminderConfig = Annotated[
    EmailReminder | WebhookReminder,
    Field(discriminator="channel"),
]


# 3. Create / Update / Read Schemas
class TodoCreate(BaseModel):
    title: StrippedStr = Field(min_length=2, max_length=200)
    description: StrippedStr | None = None
    priority: int = Field(default=3, ge=1, le=5)  # Matches DB CHECK (1..5)
    due_date: datetime | None = None
    reminder: ReminderConfig | None = None

    @field_validator("due_date")
    @classmethod
    def due_date_must_be_future(cls, value: datetime | None) -> datetime | None:
        if value is not None:
            # Ensure timezone-aware UTC so Postgres TIMESTAMPTZ never throws TypeError
            if value.tzinfo is None:
                value = value.replace(tzinfo=timezone.utc)
            if value <= datetime.now(timezone.utc):
                raise ValueError("due_date must be in the future")
        return value


class TodoUpdate(BaseModel):
    title: StrippedStr | None = Field(default=None, min_length=2, max_length=200)
    description: StrippedStr | None = None
    status: TodoStatus | None = None
    priority: int | None = Field(default=None, ge=1, le=5)
    due_date: datetime | None = None
    reminder: ReminderConfig | None = None


class TodoRead(BaseModel):
    id: int
    user_id: int
    title: str
    description: str | None
    status: TodoStatus
    priority: int
    due_date: datetime | None
    reminder: ReminderConfig | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)