from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel

from app.models import ApplicationStatus


class JobApplicationCreate(BaseModel):
    company: str
    role: str
    status: ApplicationStatus = ApplicationStatus.applied
    location: Optional[str] = None
    url: Optional[str] = None
    applied_on: Optional[date] = None
    notes: Optional[str] = None


class JobApplicationUpdate(BaseModel):
    company: Optional[str] = None
    role: Optional[str] = None
    status: Optional[ApplicationStatus] = None
    location: Optional[str] = None
    url: Optional[str] = None
    applied_on: Optional[date] = None
    notes: Optional[str] = None


class JobApplicationRead(BaseModel):
    id: int
    company: str
    role: str
    status: ApplicationStatus
    location: Optional[str]
    url: Optional[str]
    applied_on: Optional[date]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime


class ReminderCreate(BaseModel):
    application_id: int
    remind_at: datetime
    message: Optional[str] = None


class ReminderUpdate(BaseModel):
    remind_at: Optional[datetime] = None
    message: Optional[str] = None
    done: Optional[bool] = None


class ReminderRead(BaseModel):
    id: int
    application_id: int
    remind_at: datetime
    message: Optional[str]
    done: bool
    created_at: datetime


class AnalyticsSummary(BaseModel):
    total: int
    by_status: dict[ApplicationStatus, int]

