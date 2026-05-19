import os
import uuid

import aiofiles
from fastapi import APIRouter, File, HTTPException, UploadFile

from app.workers import celery_app

router = APIRouter()

# Local storage fallback for uploaded PDFs during development
STORAGE_DIR = os.getenv("PDF_STORAGE", "storage")


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)) -> dict:
    """Save uploaded PDF and enqueue an async parsing pipeline via Celery.

    Returns a generated `document_id` and saved path.
    """
    os.makedirs(STORAGE_DIR, exist_ok=True)
    document_id = str(uuid.uuid4())
    filename = f"{document_id}_{file.filename}"
    dest_path = os.path.join(STORAGE_DIR, filename)
    try:
        async with aiofiles.open(dest_path, "wb") as out_file:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                await out_file.write(chunk)
    except Exception as exc:  # pragma: no cover - IO error passthrough
        raise HTTPException(status_code=500, detail="Failed to save uploaded file") from exc

    # Enqueue background processing task. Task name is defined in celery_app.
    celery_app.celery.send_task("process_pdf_pipeline", args=[document_id, dest_path])

    return {"document_id": document_id, "path": dest_path}
