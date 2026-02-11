"""AICoGOV – Explainable AI-Driven Content Governance Intelligence Platform."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db import init_db
from app.api.routes import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield
    # shutdown if needed


app = FastAPI(
    title="AICoGOV",
    description="Explainable AI-Driven Content Governance Intelligence Platform – Policy & governance decision support for streaming services.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/")
def root():
    return {
        "name": "AICoGOV",
        "description": "Explainable AI-Driven Content Governance Intelligence Platform",
        "docs": "/docs",
        "api": "/api/v1",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
