"""Run vector indexing in a process isolated from TensorFlow."""

import asyncio
import logging
import sys
from uuid import UUID

from app.db.session import AsyncSessionLocal, engine
from app.services.rag_service import index_document

logger = logging.getLogger("intellivision.indexing_worker")


async def main(document_id: UUID) -> None:
    try:
        async with AsyncSessionLocal() as db:
            count = await index_document(db, document_id)

        print(f"INDEXING_SUCCEEDED chunks={count}", flush=True)
        logger.info("Indexed document %s into %s chunks", document_id, count)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m app.indexing_worker DOCUMENT_UUID")

    asyncio.run(main(UUID(sys.argv[1])))
