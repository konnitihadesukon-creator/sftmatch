from fastapi import APIRouter
from .routes import router as auto_router
from .prefs_routes import router as prefs_router
from .reports_routes import router as reports_router

api_router = APIRouter()
api_router.include_router(auto_router, prefix="/v1", tags=["auto"])
api_router.include_router(prefs_router, prefix="/v1", tags=["preferences"])
api_router.include_router(reports_router, prefix="/v1", tags=["reports"])
