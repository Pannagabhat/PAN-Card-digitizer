# app/schemas.py
from pydantic import BaseModel
from typing import Optional, Dict, Any


class UploadResponse(BaseModel):
    task_id: str


class PanDetails(BaseModel):
    pan_number: Optional[str] = None
    name: Optional[str] = None
    father_name: Optional[str] = None
    date_of_birth: Optional[str] = None


class TaskResult(BaseModel):
    status: str
    result: Optional[PanDetails] = None
    raw_text: Optional[str] = None
    error: Optional[str] = None


class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    result: Optional[PanDetails] = None
    raw_text: Optional[str] = None
    error: Optional[str] = None
