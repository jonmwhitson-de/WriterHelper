"""Health check endpoints."""

from fastapi import APIRouter

from app.config import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    """Basic health check endpoint."""
    return {"status": "healthy"}


@router.get("/health/detailed")
async def detailed_health_check():
    """Detailed health check with service status."""
    checks = {
        "api": "healthy",
        "database": "unknown",
        "vllm": "unknown",
        "embeddings": "unknown",
    }

    # Check database
    try:
        from sqlmodel import Session, text

        from app.database import engine

        with Session(engine) as session:
            session.exec(text("SELECT 1"))
        checks["database"] = "healthy"
    except Exception as e:
        checks["database"] = f"unhealthy: {str(e)}"

    # Check vLLM
    try:
        import httpx

        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{settings.vllm_endpoint}/health")
            checks["vllm"] = "healthy" if response.status_code == 200 else "unhealthy"
    except Exception:
        checks["vllm"] = "unavailable"

    # Embeddings model status
    try:
        from sentence_transformers import SentenceTransformer

        # Check if model is loadable (cached after first load)
        SentenceTransformer(settings.embedding_model)
        checks["embeddings"] = "healthy"
    except Exception as e:
        checks["embeddings"] = f"unhealthy: {str(e)}"

    overall = "healthy" if all(v == "healthy" for v in checks.values()) else "degraded"

    return {
        "status": overall,
        "checks": checks,
        "provider_mode": settings.provider_mode,
    }
