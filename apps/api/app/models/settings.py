"""Application settings database model."""

from typing import Literal, Optional

from sqlmodel import Field, SQLModel


class AppSettings(SQLModel, table=True):
    """Single-row application settings table."""

    __tablename__ = "app_settings"

    id: int = Field(default=1, primary_key=True)

    # Provider settings
    active_provider: str = Field(default="vllm")  # vllm, xai, or hybrid
    vllm_endpoint: str = Field(default="http://vllm:8000")
    xai_api_key: Optional[str] = Field(default=None)
    xai_model: str = Field(default="grok-2-latest")
    hybrid_fallback_enabled: bool = Field(default=False)
    cloud_consent_given: bool = Field(default=False)

    # Embedding settings
    embedding_model: str = Field(default="all-MiniLM-L6-v2")
    chunk_size: int = Field(default=512)
    chunk_overlap: int = Field(default=50)
    retrieval_top_k: int = Field(default=5)


class AppSettingsUpdate(SQLModel):
    """Schema for updating settings."""

    active_provider: Optional[Literal["vllm", "xai", "hybrid"]] = None
    vllm_endpoint: Optional[str] = None
    xai_api_key: Optional[str] = None
    xai_model: Optional[str] = None
    hybrid_fallback_enabled: Optional[bool] = None
    cloud_consent_given: Optional[bool] = None
    chunk_size: Optional[int] = None
    chunk_overlap: Optional[int] = None
    retrieval_top_k: Optional[int] = None


class AppSettingsRead(SQLModel):
    """Schema for reading settings (hides API key)."""

    id: int
    active_provider: str
    vllm_endpoint: str
    xai_api_key_set: bool  # Whether API key is configured
    xai_model: str
    hybrid_fallback_enabled: bool
    cloud_consent_given: bool
    embedding_model: str
    chunk_size: int
    chunk_overlap: int
    retrieval_top_k: int


class ProviderStatus(SQLModel):
    """Provider availability status."""

    vllm_available: bool
    xai_available: bool
    xai_configured: bool
    active_provider: str
    provider_mode: str
