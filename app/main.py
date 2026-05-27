# app/main.py
import os
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, UploadFile, File, HTTPException
from celery.result import AsyncResult

from .celery_app import celery_app
from app.celery_app import celery_app   
from app.tasks import process_pan_task
from .schemas import UploadResponse, TaskStatusResponse, PanDetails

# import fcntl

app = FastAPI(title="PAN Card Digitizer")

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@app.post("/pan/upload", response_model=UploadResponse)
async def upload_pan_card(file: UploadFile = File(...)):
    """
    Upload PAN card image -> enqueue Celery task -> return task_id.
    """
    # Basic validation
    allowed_types = ["image/", "application/pdf"]
    if not any(file.content_type.startswith(t) for t in allowed_types):
        raise HTTPException(
        status_code=400,
        detail="File must be an image or PDF."
    )

    # Save file
    file_ext = os.path.splitext(file.filename)[1] or ".jpg"
    file_name = f"{uuid4()}{file_ext}"
    file_path = UPLOAD_DIR / file_name

    file_bytes = await file.read()
    with open(file_path, "wb") as f:
        f.write(file_bytes)

    # Enqueue Celery task
    task = process_pan_task.delay(str(file_path))

    return UploadResponse(task_id=task.id)


@app.get("/pan/result/{task_id}", response_model=TaskStatusResponse)
def get_pan_result(task_id: str):
    """
    Check Celery task status and return result if finished.
    """
    async_result = AsyncResult(task_id, app=celery_app)
    # print("RESULT:", async_result.result)

    status = async_result.status

    if status == "PENDING":
        return TaskStatusResponse(
            task_id=task_id,
            status="PENDING",
            result=None,
            raw_text=None,
            error=None,
        )

    if status == "STARTED":
        return TaskStatusResponse(
            task_id=task_id,
            status="STARTED",
            result=None,
            raw_text=None,
            error=None,
        )

    if status == "SUCCESS":
        data = async_result.result or {}
        # print(data)
        details_dict = data.get("details")
        raw_text = data.get("raw_text")
        error = data.get("error")
        print("DETAILS DICT:", details_dict)

        details = PanDetails(**details_dict) if details_dict else None
        print("DETAILS:", details)

        return TaskStatusResponse(
            task_id=task_id,
            status="SUCCESS",
            result=details,
            raw_text=raw_text,
            error=error,
        )

    if status == "FAILURE":
        # async_result.result usually contains the exception
        err = str(async_result.result)
        return TaskStatusResponse(
            task_id=task_id,
            status="FAILURE",
            result=None,
            raw_text=None,
            error=err,
        )

    # For any other statuses
    return TaskStatusResponse(
        task_id=task_id,
        status=status,
        result=None,
        raw_text=None,
        error=None,
    )
