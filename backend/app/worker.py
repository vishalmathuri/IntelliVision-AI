"""Start with: uv run python -m app.worker"""
import asyncio
import logging
import os
import socket
import uuid

from app.core.config import settings
from app.db.session import AsyncSessionLocal, engine
from app.services.analysis_service import process_document
from app.services.job_service import (
    claim_next_job, fail_job, finish_job, heartbeat_job, recover_stale_jobs,
)

logger = logging.getLogger("intellivision.worker")
WORKER_ID = f"{socket.gethostname()}-{os.getpid()}-{uuid.uuid4().hex[:8]}"


async def maintain_lease(job_id: uuid.UUID) -> None:
    interval = max(15, settings.worker_lease_seconds // 3)
    while True:
        await asyncio.sleep(interval)
        async with AsyncSessionLocal() as db:
            await heartbeat_job(db, job_id, WORKER_ID)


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
