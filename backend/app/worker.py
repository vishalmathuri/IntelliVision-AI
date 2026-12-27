"""Start with: uv run python -m app.worker"""

import asyncio
import logging
import os
import socket
import sys
import uuid
from pathlib import Path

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

logger = logging.getLogger("intellivision.worker")
WORKER_ID = f"{socket.gethostname()}-{os.getpid()}-{uuid.uuid4().hex[:8]}"
BACKEND_ROOT = Path(__file__).resolve().parents[1]


async def maintain_lease(job_id: uuid.UUID) -> None:
    interval = max(15, settings.worker_lease_seconds // 3)

    while True:
        await asyncio.sleep(interval)

        async with AsyncSessionLocal() as db:
            await heartbeat_job(db, job_id, WORKER_ID)


async def run_isolated_vector_indexing(document_id: uuid.UUID) -> None:
    """Run PyTorch/SentenceTransformers outside the TensorFlow worker process."""

    process = await asyncio.create_subprocess_exec(
        sys.executable,
        "-m",
        "app.indexing_worker",
        str(document_id),
        cwd=str(BACKEND_ROOT),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )

    output, _ = await process.communicate()
    output_text = output.decode("utf-8", errors="replace").strip()

    if output_text:
        logger.info(
            "Vector indexer output for document %s:\n%s",
            document_id,
            output_text[-6000:],
        )

    if process.returncode != 0:
        raise RuntimeError(
            "Isolated vector indexing process failed "
            f"(exit code {process.returncode}): {output_text[-3000:]}"
        )

    if "INDEXING_SUCCEEDED" not in output_text:
        raise RuntimeError("Vector indexing process exited without confirming success.")


async def run_optional_enrichment(document_id: uuid.UUID) -> None:
    # Classification remains optional: a missing or failing classifier
    # must not prevent document processing and RAG indexing.
    async with AsyncSessionLocal() as db:
        try:
            from app.services.analysis_service import get_document_analysis

            analysis = await get_document_analysis(db, document_id)

            if analysis is not None:
                prediction = await run_in_threadpool(
                    predict_category,
                    analysis.extracted_text,
                )

                await persist_classification(db, document_id, prediction)
                logger.info("Classified document %s", document_id)

        except FileNotFoundError:
            logger.info(
                "Classifier model not installed; skipping classification for %s",
                document_id,
            )
        except Exception:
            logger.exception(
                "Optional classification failed for document %s",
                document_id,
            )

    # Vector indexing is required for successful completion of this pipeline.
    # Its separate process prevents TensorFlow/PyTorch native runtime conflicts.
    await run_isolated_vector_indexing(document_id)

    logger.info("Vector indexing completed for document %s", document_id)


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
            await fail_job(
                db,
                job.id,
                WORKER_ID,
                f"{type(exc).__name__}: {exc}",
            )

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
