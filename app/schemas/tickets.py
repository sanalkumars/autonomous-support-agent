import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TicketCreate(BaseModel):
    customer_id: uuid.UUID
    subject: str = Field(min_length=5, max_length=255)
    description: str = Field(min_length=10)


class TicketUpdate(BaseModel):
    subject: str | None = Field(default=None, min_length=5, max_length=255)
    description: str | None = Field(default=None, min_length=10)
    status: str | None = None
    priority: str | None = None
    category: str | None = None


class TicketResponse(BaseModel):
    id: uuid.UUID
    customer_id: uuid.UUID
    subject: str
    description: str
    status: str
    priority: str
    category: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)