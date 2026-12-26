from fastapi import APIRouter

from app.api.v1.endpoints import (
    analysis,
    analytics,
    auth,
    classification,
    documents,
    health,
    jobs,
    rag,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(documents.router)
api_router.include_router(analysis.router)
api_router.include_router(jobs.router)
api_router.include_router(rag.router)
api_router.include_router(classification.router)
api_router.include_router(analytics.router)
