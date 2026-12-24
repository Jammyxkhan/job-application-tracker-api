"""Job Application Tracker API.

A small REST API to track job applications: company, role, status
(applied / screening / interview / offer / rejected / withdrawn), dates
and notes. Built with FastAPI, SQLAlchemy and SQLite.
"""

from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, engine, get_db
from .models import ApplicationStatus

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Job Application Tracker API",
    description="Track job applications with full CRUD and status filtering.",
    version="1.0.0",
)


def get_application_or_404(db: Session, application_id: int) -> models.Application:
    application = db.query(models.Application).filter(models.Application.id == application_id).first()
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return application


@app.get("/")
def root():
    return {"message": "Job Application Tracker API is running!", "docs": "/docs"}


@app.post("/applications", response_model=schemas.ApplicationOut, status_code=201)
def create_application(payload: schemas.ApplicationCreate, db: Session = Depends(get_db)):
    application = models.Application(**payload.model_dump())
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


@app.get("/applications", response_model=List[schemas.ApplicationOut])
def list_applications(
    status: Optional[ApplicationStatus] = Query(default=None, description="Filter by status"),
    company: Optional[str] = Query(default=None, description="Filter by company name (partial match)"),
    db: Session = Depends(get_db),
):
    query = db.query(models.Application)
    if status is not None:
        query = query.filter(models.Application.status == status)
    if company:
        query = query.filter(models.Application.company.ilike(f"%{company}%"))
    return query.order_by(models.Application.applied_date.desc(), models.Application.id.desc()).all()


@app.get("/applications/summary")
def applications_summary(db: Session = Depends(get_db)):
    applications = db.query(models.Application).all()
    by_status = {status.value: 0 for status in ApplicationStatus}
    for application in applications:
        by_status[application.status.value] += 1
    return {"total": len(applications), "by_status": by_status}


@app.get("/applications/{application_id}", response_model=schemas.ApplicationOut)
def get_application(application_id: int, db: Session = Depends(get_db)):
    return get_application_or_404(db, application_id)


@app.patch("/applications/{application_id}", response_model=schemas.ApplicationOut)
def update_application(
    application_id: int, payload: schemas.ApplicationUpdate, db: Session = Depends(get_db)
):
    application = get_application_or_404(db, application_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(application, field, value)
    db.commit()
    db.refresh(application)
    return application


@app.delete("/applications/{application_id}", status_code=204)
def delete_application(application_id: int, db: Session = Depends(get_db)):
    application = get_application_or_404(db, application_id)
    db.delete(application)
    db.commit()
    return None
