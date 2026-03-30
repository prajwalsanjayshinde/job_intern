from __future__ import annotations

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlmodel import Session, col, func, select

from app.db import get_session
from app.models import ApplicationStatus, JobApplication, Reminder
from app.ratelimit import limiter
from app.schemas import (
    AnalyticsSummary,
    JobApplicationCreate,
    JobApplicationRead,
    JobApplicationUpdate,
    ReminderCreate,
    ReminderRead,
    ReminderUpdate,
)

router = APIRouter(prefix="/api/v1")


@router.get("/health")
@limiter.limit("60/minute")
def health(request: Request):
    return {"status": "ok", "time": datetime.utcnow().isoformat()}


@router.post("/applications", response_model=JobApplicationRead, status_code=status.HTTP_201_CREATED)
@limiter.limit("30/minute")
def create_application(request: Request, payload: JobApplicationCreate, session: Session = Depends(get_session)):
    app_obj = JobApplication(**payload.model_dump())
    session.add(app_obj)
    session.commit()
    session.refresh(app_obj)
    return app_obj


@router.get("/applications", response_model=list[JobApplicationRead])
def list_applications(
    status_: Optional[ApplicationStatus] = Query(default=None, alias="status"),
    company: Optional[str] = None,
    q: Optional[str] = Query(default=None, description="Search in company/role/notes"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_session),
):
    stmt = select(JobApplication)
    if status_ is not None:
        stmt = stmt.where(JobApplication.status == status_)
    if company:
        stmt = stmt.where(JobApplication.company == company)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(
            col(JobApplication.company).like(like)
            | col(JobApplication.role).like(like)
            | col(JobApplication.notes).like(like)
        )
    stmt = stmt.order_by(JobApplication.updated_at.desc()).offset(offset).limit(limit)
    return session.exec(stmt).all()


@router.get("/applications/{application_id}", response_model=JobApplicationRead)
def get_application(application_id: int, session: Session = Depends(get_session)):
    obj = session.get(JobApplication, application_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Application not found")
    return obj


@router.patch("/applications/{application_id}", response_model=JobApplicationRead)
def update_application(application_id: int, payload: JobApplicationUpdate, session: Session = Depends(get_session)):
    obj = session.get(JobApplication, application_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Application not found")

    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(obj, k, v)
    obj.updated_at = datetime.utcnow()

    session.add(obj)
    session.commit()
    session.refresh(obj)
    return obj


@router.delete("/applications/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(application_id: int, session: Session = Depends(get_session)):
    obj = session.get(JobApplication, application_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Application not found")
    session.delete(obj)
    session.commit()
    return None


@router.post("/reminders", response_model=ReminderRead, status_code=status.HTTP_201_CREATED)
def create_reminder(payload: ReminderCreate, session: Session = Depends(get_session)):
    if not session.get(JobApplication, payload.application_id):
        raise HTTPException(status_code=404, detail="Application not found")
    reminder = Reminder(**payload.model_dump())
    session.add(reminder)
    session.commit()
    session.refresh(reminder)
    return reminder


@router.get("/reminders", response_model=list[ReminderRead])
def list_reminders(
    application_id: Optional[int] = None,
    done: Optional[bool] = None,
    due_before: Optional[datetime] = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_session),
):
    stmt = select(Reminder)
    if application_id is not None:
        stmt = stmt.where(Reminder.application_id == application_id)
    if done is not None:
        stmt = stmt.where(Reminder.done == done)
    if due_before is not None:
        stmt = stmt.where(Reminder.remind_at <= due_before)
    stmt = stmt.order_by(Reminder.remind_at.asc()).offset(offset).limit(limit)
    return session.exec(stmt).all()


@router.patch("/reminders/{reminder_id}", response_model=ReminderRead)
def update_reminder(reminder_id: int, payload: ReminderUpdate, session: Session = Depends(get_session)):
    obj = session.get(Reminder, reminder_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Reminder not found")
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(obj, k, v)
    session.add(obj)
    session.commit()
    session.refresh(obj)
    return obj


@router.delete("/reminders/{reminder_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reminder(reminder_id: int, session: Session = Depends(get_session)):
    obj = session.get(Reminder, reminder_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Reminder not found")
    session.delete(obj)
    session.commit()
    return None


@router.get("/analytics/summary", response_model=AnalyticsSummary)
def analytics_summary(session: Session = Depends(get_session)):
    total = session.exec(select(func.count()).select_from(JobApplication)).one()
    rows = session.exec(
        select(JobApplication.status, func.count()).group_by(JobApplication.status)
    ).all()
    by_status = {status_: count for status_, count in rows}
    for s in ApplicationStatus:
        by_status.setdefault(s, 0)
    return AnalyticsSummary(total=total, by_status=by_status)

