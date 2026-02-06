"""xAI Grok provider for cloud inference."""

import json
from typing import Any, AsyncGenerator

import httpx

from .base import GenerationRequest, LLMProvider


class XAIProvider(LLMProvider):
    """Provider for xAI Grok cloud inference."""

    def __init__(
        self,
        api_key: str,
        endpoint: str = "https://api.x.ai/v1",
        model: str = "grok-2-latest",
        timeout: float = 120.0,
    ):
        self.api_key = api_key
        self.endpoint = endpoint.rstrip("/")
        self.model = model
        self.timeout = timeout

    @property
    def name(self) -> str:
        return "xai"

    @property
    def is_cloud(self) -> bool:
        return True

    async def generate_stream(
        self,
        request: GenerationRequest
    ) -> AsyncGenerator[dict[str, Any], None]:
        """Stream tokens from xAI Grok API."""
        messages = []

        if request.system_prompt:
            messages.append({
                "role": "system",
                "content": request.system_prompt
            })

        messages.append({
            "role": "user",
            "content": request.prompt
        })

        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
            "stream": True,
        }

        if request.stop_sequences:
            payload["stop"] = request.stop_sequences

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                async with client.stream(
                    "POST",
                    f"{self.endpoint}/chat/completions",
                    json=payload,
                    headers=headers,
                ) as response:
                    response.raise_for_status()

                    async for line in response.aiter_lines():
                        if not line:
                            continue

                        if line.startswith("data: "):
                            data = line[6:]

                            if data == "[DONE]":
                                yield {
                                    "event": "done",
                                    "data": {"finish_reason": "stop"}
                                }
                                break

                            try:
                                chunk = json.loads(data)
                                choices = chunk.get("choices", [])

                                if choices:
                                    delta = choices[0].get("delta", {})
                                    content = delta.get("content")
                                    finish_reason = choices[0].get("finish_reason")

                                    if content:
                                        yield {
                                            "event": "token",
                                            "data": {"content": content}
                                        }

                                    if finish_reason:
                                        usage = chunk.get("usage")
                                        yield {
                                            "event": "done",
                                            "data": {
                                                "finish_reason": finish_reason,
                                                "usage": usage,
                                            }
                                        }
                            except json.JSONDecodeError:
                                continue

        except httpx.HTTPStatusError as e:
            error_msg = f"xAI API error: {e.response.status_code}"
            if e.response.status_code == 401:
                error_msg = "Invalid xAI API key"
            elif e.response.status_code == 429:
                error_msg = "xAI rate limit exceeded"

            yield {
                "event": "error",
                "data": {
                    "error": error_msg,
                    "code": f"HTTP_{e.response.status_code}"
                }
            }
        except httpx.ConnectError:
            yield {
                "event": "error",
                "data": {
                    "error": "Failed to connect to xAI API",
                    "code": "CONNECTION_ERROR"
                }
            }
        except Exception as e:
            yield {
                "event": "error",
                "data": {
                    "error": str(e),
                    "code": "UNKNOWN_ERROR"
                }
            }

    async def health_check(self) -> bool:
        """Check if xAI API is accessible."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.endpoint}/models",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                )
                return response.status_code == 200
        except Exception:
            return False
