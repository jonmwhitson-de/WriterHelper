"""Provider factory for managing LLM providers."""

from typing import TYPE_CHECKING

from app.config import settings

from .base import LLMProvider
from .mock_provider import MockProvider

if TYPE_CHECKING:
    from .vllm_provider import VLLMProvider
    from .xai_provider import XAIProvider


class ProviderFactory:
    """Factory for creating and managing LLM providers."""

    _instance: "ProviderFactory | None" = None
    _vllm: "VLLMProvider | None" = None
    _xai: "XAIProvider | None" = None
    _mock: MockProvider | None = None

    def __new__(cls) -> "ProviderFactory":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def get_mock(self) -> MockProvider:
        """Get mock provider for testing."""
        if self._mock is None:
            self._mock = MockProvider()
        return self._mock

    def get_vllm(self) -> "VLLMProvider":
        """Get vLLM provider for local inference."""
        if self._vllm is None:
            from .vllm_provider import VLLMProvider
            self._vllm = VLLMProvider(
                endpoint=settings.vllm_endpoint,
                model=settings.vllm_model,
            )
        return self._vllm

    def get_xai(self, api_key: str | None = None) -> "XAIProvider":
        """Get xAI provider for cloud inference."""
        key = api_key or settings.xai_api_key
        if not key:
            raise ValueError("xAI API key not configured")

        from .xai_provider import XAIProvider
        # Always create new instance with current API key
        self._xai = XAIProvider(
            api_key=key,
            endpoint=settings.xai_endpoint,
            model=settings.xai_model,
        )
        return self._xai

    async def get_provider(
        self,
        prefer_cloud: bool = False,
        require_cloud_consent: bool = True,
        cloud_consent_given: bool = False,
    ) -> LLMProvider:
        """
        Get the appropriate provider based on settings and preferences.

        Args:
            prefer_cloud: If True and hybrid mode, prefer cloud provider
            require_cloud_consent: If True, require consent for cloud providers
            cloud_consent_given: Whether user has consented to cloud processing

        Returns:
            The appropriate LLM provider

        Raises:
            RuntimeError: If no provider is available
        """
        mode = settings.provider_mode

        if mode == "local_only":
            # Only use local vLLM
            provider = self.get_vllm()
            if await provider.health_check():
                return provider
            # Fall back to mock for development
            return self.get_mock()

        elif mode == "hybrid":
            if prefer_cloud and settings.xai_api_key:
                # Check consent for cloud
                if require_cloud_consent and not cloud_consent_given:
                    raise RuntimeError("Cloud consent required for xAI provider")

                xai = self.get_xai()
                if await xai.health_check():
                    return xai

            # Try vLLM first
            vllm = self.get_vllm()
            if await vllm.health_check():
                return vllm

            # Fall back to cloud if available and consented
            if settings.xai_api_key and (not require_cloud_consent or cloud_consent_given):
                xai = self.get_xai()
                if await xai.health_check():
                    return xai

            # Last resort: mock
            return self.get_mock()

        raise RuntimeError(f"Unknown provider mode: {mode}")


# Global factory instance
_factory = ProviderFactory()


def get_provider_factory() -> ProviderFactory:
    """Get the global provider factory instance."""
    return _factory


async def get_default_provider() -> LLMProvider:
    """Get the default provider based on current settings."""
    return await _factory.get_provider()
