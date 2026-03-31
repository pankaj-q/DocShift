from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class ConversionStatus(str, Enum):
    PENDING = "pending"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    ERROR = "error"


class ConversionCreate(BaseModel):
    target_format: str = Field(..., min_length=2, max_length=10)


class ConversionResponse(BaseModel):
    id: str
    filename: str
    original_format: str
    target_format: str
    status: ConversionStatus
    progress: int = 0
    file_size: Optional[int] = None
    download_url: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ConversionListResponse(BaseModel):
    conversions: list[ConversionResponse]
    total: int


class FormatInfo(BaseModel):
    extension: str
    name: str
    can_convert_from: list[str]
    can_convert_to: list[str]


class FormatsResponse(BaseModel):
    formats: list[FormatInfo]


class HealthResponse(BaseModel):
    status: str
    version: str


class ErrorResponse(BaseModel):
    detail: str
