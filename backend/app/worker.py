"""Start with: uv run python -m app.worker"""
import asyncio
import logging
import os
import socket
import uuid

from fastapi.concurrency import run_in_threadpool

from app.core.config import settings
from app.db.session import AsyncSessionLocal, engine
from app.services.analysis_service import process_document
from app.services.classification_service import persist_classification, predict_category
from app.services.job_service import (
    claim_next_job,
    fail_job,
    finish_job,
    heartbeat_job,
    recover_stale_jobs,
)
from app.services.rag_service import index_document

logger = logging.getLogger("intellivision.worker")
WORKER_ID = f"{socket.gethostname()}-{os.getpid()}-{uuid.uuid4().hex[:8]}"


async def maintain_lease(job_id: uuid.UUID) -> None:
    interval = max(15, settings.worker_lease_seconds // 3)
    while True:
        await asyncio.sleep(interval)
        async with AsyncSessionLocal() as db:
            await heartbeat_job(db, job_id, WORKER_ID)


async def run_optional_enrichment(document_id: uuid.UUID) -> None:
    async with AsyncSessionLocal() as db:
        try:
            from app.services.analysis_service import get_document_analysis

            analysis = await get_document_analysis(db, document_id)
            if analysis is not None:
                prediction = await run_in_threadpool(predict_category, analysis.extracted_text)
                await persist_classification(db, document_id, prediction)
                logger.info("Classified document %s", document_id)
        except FileNotFoundError:
            logger.info("Classifier model not installed; skipping classification for %s", document_id)
        except Exception:
            logger.exception("Optional classification failed for document %s", document_id)

    async with AsyncSessionLocal() as db:
        try:
            count = await index_document(db, document_id)
            logger.info("Indexed document %s into %s chunks", document_id, count)
        except Exception:
            await db.rollback()
            logger.exception("Optional vector indexing failed for document %s", document_id)


async def run_once() -> bool:
    async with AsyncSessionLocal() as db:
        await recover_stale_jobs(db, settings.worker_lease_seconds)
        job = await claim_next_job(db, WORKER_ID)
    if job is None:
        return False

    heartbeat = asyncio.create_task(maintain_lease(job.id))
    try:
        async with AsyncSessionLocal() as db:
            await process_document(db, job.document_id)
        await run_optional_enrichment(job.document_id)
        async with AsyncSessionLocal() as db:
            await finish_job(db, job.id, WORKER_ID)
        logger.info("Completed job %s", job.id)
    except Exception as exc:
        logger.exception("Job %s failed", job.id)
        async with AsyncSessionLocal() as db:
            await fail_job(db, job.id, WORKER_ID, f"{type(exc).__name__}: {exc}")
    finally:
        heartbeat.cancel()
        try:
            await heartbeat
        except asyncio.CancelledError:
            pass
    return True


async def main() -> None:
    logging.basicConfig(level=settings.log_level.upper())
    logger.info("Worker %s started", WORKER_ID)
    try:
        while True:
            if not await run_once():
                await asyncio.sleep(settings.worker_poll_interval_seconds)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
