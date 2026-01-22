"""
API Routes
==========

FastAPI router definitions.
"""

from fastapi import APIRouter

from .auth import router as auth_router
from .samples import router as samples_router
from .events import router as events_router
from .reports import router as reports_router

# Main API router
api_router = APIRouter()

# Include all sub-routers
api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_router.include_router(samples_router, prefix="/samples", tags=["Samples"])
api_router.include_router(events_router, prefix="/events", tags=["Chain Events"])
api_router.include_router(reports_router, prefix="/reports", tags=["Reports"])

__all__ = ["api_router"]
