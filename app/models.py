from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Optional

from sqlmodel import Field, SQLModel


class ApplicationStatus(str, Enum):
    applied = "applied"
    screening = "screening"
    interview = "interview"
    offer = "offer"
    rejected = "rejected"
    withdrawn = "withdrawn"


class JobApplication(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    company: str
    role: str
    status: ApplicationStatus = Field(default=ApplicationStatus.applied)

    location: Optional[str] = None
    url: Optional[str] = None

    applied_on: Optional[date] = None
    notes: Optional[str] = None

    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    updated_at: datetime = Field(default_factory=datetime.utcnow, index=True)


class Reminder(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    application_id: int = Field(index=True)
    remind_at: datetime = Field(index=True)
    message: Optional[str] = None
    done: bool = Field(default=False, index=True)

    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)

