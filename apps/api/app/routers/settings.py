"""Settings API endpoints."""

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.database import get_session
from app.models.settings import (
    AppSettings,
    AppSettingsRead,
    AppSettingsUpdate,
    ProviderStatus,
)
from app.providers.factory import get_provider_factory

router = APIRouter(prefix="/settings", tags=["settings"])


def get_or_create_settings(session: Session) -> AppSettings:
    """Get settings or create default."""
    settings = session.get(AppSettings, 1)
    if not settings:
        settings = AppSettings()
        session.add(settings)
        session.commit()
        session.refresh(settings)
    return settings


@router.get("", response_model=AppSettingsRead)
async def get_settings(
    session: Session = Depends(get_session),
):
    """Get current application settings."""
    settings = get_or_create_settings(session)

    return AppSettingsRead(
        id=settings.id,
        active_provider=settings.active_provider,
        vllm_endpoint=settings.vllm_endpoint,
        xai_api_key_set=bool(settings.xai_api_key),
        xai_model=settings.xai_model,
        hybrid_fallback_enabled=settings.hybrid_fallback_enabled,
        cloud_consent_given=settings.cloud_consent_given,
        embedding_model=settings.embedding_model,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        retrieval_top_k=settings.retrieval_top_k,
    )


@router.put("", response_model=AppSettingsRead)
async def update_settings(
    data: AppSettingsUpdate,
    session: Session = Depends(get_session),
):
    """Update application settings."""
    settings = get_or_create_settings(session)

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(settings, key, value)

    session.add(settings)
    session.commit()
    session.refresh(settings)

    return AppSettingsRead(
        id=settings.id,
        active_provider=settings.active_provider,
        vllm_endpoint=settings.vllm_endpoint,
        xai_api_key_set=bool(settings.xai_api_key),
        xai_model=settings.xai_model,
        hybrid_fallback_enabled=settings.hybrid_fallback_enabled,
        cloud_consent_given=settings.cloud_consent_given,
        embedding_model=settings.embedding_model,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        retrieval_top_k=settings.retrieval_top_k,
    )


@router.get("/provider-status", response_model=ProviderStatus)
async def get_provider_status(
    session: Session = Depends(get_session),
):
    """Check provider availability status."""
    settings = get_or_create_settings(session)
    factory = get_provider_factory()

    # Check vLLM
    vllm = factory.get_vllm()
    vllm_available = await vllm.health_check()

    # Check xAI
    xai_configured = bool(settings.xai_api_key)
    xai_available = False
    if xai_configured:
        try:
            xai = factory.get_xai(settings.xai_api_key)
            xai_available = await xai.health_check()
        except Exception:
            pass

    # Determine provider mode from env
    from app.config import settings as app_settings
    provider_mode = app_settings.provider_mode

    return ProviderStatus(
        vllm_available=vllm_available,
        xai_available=xai_available,
        xai_configured=xai_configured,
        active_provider=settings.active_provider,
        provider_mode=provider_mode,
    )


@router.post("/test-provider")
async def test_provider(
    session: Session = Depends(get_session),
):
    """Test current provider connection."""
    settings = get_or_create_settings(session)
    factory = get_provider_factory()

    try:
        provider = await factory.get_provider(
            prefer_cloud=settings.active_provider == "xai",
            cloud_consent_given=settings.cloud_consent_given,
        )

        is_healthy = await provider.health_check()

        return {
            "success": is_healthy,
            "provider": provider.name,
            "is_cloud": provider.is_cloud,
            "message": "Provider is healthy" if is_healthy else "Provider check failed",
        }
    except Exception as e:
        return {
            "success": False,
            "provider": None,
            "is_cloud": None,
            "message": str(e),
        }
