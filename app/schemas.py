from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

Severity = Literal["low", "medium", "high", "critical"]
Status = Literal["open", "resolved"]


class IncidentCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=120)
    description: Optional[str] = Field(default=None, max_length=500)
    severity: Severity


class IncidentResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    severity: Severity
    status: Status
    created_at: datetime
    resolved_at: Optional[datetime]


class MTTRResponse(BaseModel):
    resolved_incident_count: int
    mttr_seconds: float
    mttr_hours: float
