"""Pydantic request/response schemas."""

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from .models import ApplicationStatus


class ApplicationCreate(BaseModel):
    company: str = Field(..., min_length=1, examples=["Example Technologies"])
    role: str = Field(..., min_length=1, examples=["Data Analyst"])
    status: ApplicationStatus = ApplicationStatus.applied
    location: Optional[str] = Field(default=None, examples=["Remote, India"])
    job_url: Optional[str] = None
    applied_date: date = Field(default_factory=date.today)
    deadline: Optional[date] = None
    notes: Optional[str] = None


class ApplicationUpdate(BaseModel):
    """All fields optional -- send only what you want to change."""

    company: Optional[str] = Field(default=None, min_length=1)
    role: Optional[str] = Field(default=None, min_length=1)
    status: Optional[ApplicationStatus] = None
    location: Optional[str] = None
    job_url: Optional[str] = None
    applied_date: Optional[date] = None
    deadline: Optional[date] = None
    notes: Optional[str] = None


class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company: str
    role: str
    status: ApplicationStatus
    location: Optional[str] = None
    job_url: Optional[str] = None
    applied_date: date
    deadline: Optional[date] = None
    notes: Optional[str] = None
