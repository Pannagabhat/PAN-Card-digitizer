# app/tasks.py
from app.celery_app import celery_app
from .ocr_utils import process_pan_file



@celery_app.task(name="app.tasks.process_pan")
def process_pan_task(image_path: str) -> dict:
    """
    Celery task that processes PAN image and returns OCR results.
    """
    try:
        result = process_pan_file(image_path)

        # Celery will serialize the dict
        return {
            "status": "SUCCESS",
            "details": result["details"].dict(),
            "raw_text": result["raw_text"],
        }
    except Exception as e:
        return {
            "status": "FAILURE",
            "details": None,
            "raw_text": None,
            "error": str(e),
        }
