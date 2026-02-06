"""Abstract base class for LLM providers."""

from abc import ABC, abstractmethod
from typing import Any, AsyncGenerator

from pydantic import BaseModel, Field


class GenerationRequest(BaseModel):
    """Request model for text generation."""

    prompt: str = Field(..., description="The user prompt")
    system_prompt: str | None = Field(None, description="Optional system prompt")
    max_tokens: int = Field(2048, ge=1, le=8192, description="Maximum tokens to generate")
    temperature: float = Field(0.7, ge=0.0, le=2.0, description="Sampling temperature")
    stop_sequences: list[str] | None = Field(None, description="Stop sequences")

    class Config:
        extra = "allow"


class GenerationChunk(BaseModel):
    """A single chunk from streaming generation."""

    event: str = Field(..., description="Event type: token, done, or error")
    data: dict[str, Any] = Field(default_factory=dict, description="Event data")


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Provider name for logging and display."""
        pass

    @property
    @abstractmethod
    def is_cloud(self) -> bool:
        """Whether this provider sends data to cloud services."""
        pass

    @abstractmethod
    async def generate_stream(
        self,
        request: GenerationRequest
    ) -> AsyncGenerator[dict[str, Any], None]:
        """
        Stream tokens from the LLM.

        Yields dictionaries with:
        - event: "token" | "done" | "error"
        - data: {"content": str} for tokens, {"finish_reason": str} for done
        """
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """Check if the provider is available and healthy."""
        pass

    async def generate(self, request: GenerationRequest) -> str:
        """
        Non-streaming generation. Collects all tokens.

        Default implementation uses generate_stream.
        """
        content = []
        async for chunk in self.generate_stream(request):
            if chunk.get("event") == "token":
                content.append(chunk.get("data", {}).get("content", ""))
            elif chunk.get("event") == "error":
                raise Exception(chunk.get("data", {}).get("error", "Unknown error"))
        return "".join(content)
