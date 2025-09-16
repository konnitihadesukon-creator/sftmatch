from fastapi import APIRouter
from .routes import router as auto_router

api_router = APIRouter()
api_router.include_router(auto_router, prefix="/v1", tags=["auto"])
