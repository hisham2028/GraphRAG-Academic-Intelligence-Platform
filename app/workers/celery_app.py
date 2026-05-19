import asyncio

from celery import Celery

from app.core.config import get_settings

settings = get_settings()

# Fallback to Redis connection built from settings
broker = settings.celery_broker_url or settings.redis_url
backend = settings.celery_result_backend or settings.redis_url


celery = Celery("graphrag_workers", broker=broker, backend=backend)
celery.conf.task_serializer = "json"
celery.conf.result_serializer = "json"
celery.conf.accept_content = ["json"]
celery.conf.task_track_started = True


@celery.task(name="process_pdf_pipeline")
def process_pdf_pipeline(document_id: str, file_path: str) -> dict:
    """Synchronous Celery task wrapper that runs the async processing pipeline.

    In production this would call the PDF parser, layout-aware OCR, chunking,
    vectorization and updates to Postgres/Neo4j/vector DBs.
    """

    async def _async_pipeline(doc_id: str, path: str) -> dict:
        # Placeholder for heavy async processing pipeline
        await asyncio.sleep(0.1)
        # TODO: implement parsing, chunking, embeddings, DB writes
        return {"document_id": doc_id, "status": "processing_enqueued", "path": path}

    return asyncio.run(_async_pipeline(document_id, file_path))
