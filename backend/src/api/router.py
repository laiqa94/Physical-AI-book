from fastapi import APIRouter
from . import sessions, messages, validation

# Main API router
router = APIRouter()

# Include sub-routers
router.include_router(sessions.router, tags=["sessions"])
router.include_router(messages.router, tags=["messages"])
router.include_router(validation.router, tags=["validation"])

# Health check endpoint is in main.py