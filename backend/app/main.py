import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging
from app.db.session import engine

configure_logging()

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info(
        "Starting %s",
        settings.app_name,
    )

    yield

    logger.info(
        "Shutting down %s",
        settings.app_name,
    )

    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    description=("Multimodal AI Document Intelligence Platform"),
    version="1.0.0",
    debug=settings.debug,
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "DELETE",
    ],
    allow_headers=[
        "Authorization",
        "Content-Type",
    ],
)


@app.get("/", tags=["Root"])
async def root():

    return {
        "message": "Welcome to IntelliVision AI",
        "docs": "/docs",
        "health": "/api/v1/health",
    }


app.include_router(
    api_router,
    prefix=settings.api_v1_prefix,
)
