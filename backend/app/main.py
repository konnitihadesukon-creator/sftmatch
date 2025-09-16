from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import api_router

app = FastAPI(title="ShiftMatch API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok"}

app.include_router(api_router)

@app.get("/")
async def index():
    return {
        "name": "ShiftMatch API",
        "version": "0.1.0",
        "health": "/health",
        "docs": "/docs",
        "endpoints": [
            "/v1/auto-assign (GET info, GET sample, POST compute)"
        ],
    }
