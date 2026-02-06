"""vLLM provider for local inference."""

import json
from typing import Any, AsyncGenerator

import httpx

from .base import GenerationRequest, LLMProvider


class VLLMProvider(LLMProvider):
    """Provider for local vLLM inference server."""

    def __init__(
        self,
        endpoint: str = "http://vllm:8000",
        model: str = "qwen",
        timeout: float = 120.0,
    ):
        self.endpoint = endpoint.rstrip("/")
        self.model = model
        self.timeout = timeout

    @property
    def name(self) -> str:
        return "vllm"

    @property
    def is_cloud(self) -> bool:
        return False

    async def generate_stream(
        self,
        request: GenerationRequest
    ) -> AsyncGenerator[dict[str, Any], None]:
        """Stream tokens from vLLM server."""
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

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                async with client.stream(
                    "POST",
                    f"{self.endpoint}/v1/chat/completions",
                    json=payload,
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
            yield {
                "event": "error",
                "data": {
                    "error": f"HTTP error: {e.response.status_code}",
                    "code": "HTTP_ERROR"
                }
            }
        except httpx.ConnectError:
            yield {
                "event": "error",
                "data": {
                    "error": "Failed to connect to vLLM server",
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
        """Check if vLLM server is available."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.endpoint}/health")
                return response.status_code == 200
        except Exception:
            return False
