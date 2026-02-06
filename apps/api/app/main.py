"""Fiction Studio API - Main FastAPI application."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings as app_settings
from app.database import create_db_and_tables
from app.routers import ai, documents, health, lore, lore_builder, projects, retrieval
from app.routers import settings as settings_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    create_db_and_tables()
    yield
    # Shutdown
    pass


app = FastAPI(
    title=app_settings.api_title,
    version=app_settings.api_version,
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=app_settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(ai.router, prefix="/api", tags=["ai"])
app.include_router(projects.router, prefix="/api", tags=["projects"])
app.include_router(documents.router, prefix="/api", tags=["documents"])
app.include_router(retrieval.router, prefix="/api", tags=["retrieval"])
app.include_router(lore.router, prefix="/api", tags=["lore"])
app.include_router(lore_builder.router, prefix="/api", tags=["lore-builder"])
app.include_router(settings_router.router, prefix="/api", tags=["settings"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": app_settings.api_title,
        "version": app_settings.api_version,
        "status": "running",
    }
