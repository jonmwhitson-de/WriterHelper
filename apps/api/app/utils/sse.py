"""Server-Sent Events (SSE) utilities for streaming responses."""

import asyncio
import json
from typing import Any, AsyncGenerator


async def create_sse_stream(
    generator: AsyncGenerator[dict[str, Any], None]
) -> AsyncGenerator[str, None]:
    """
    Convert an async generator to SSE format.

    Each chunk should have:
    - event: The event type (token, done, error)
    - data: The payload data

    Yields SSE-formatted strings.
    """
    try:
        async for chunk in generator:
            event_type = chunk.get("event", "message")
            data = chunk.get("data", chunk)

            # Format as SSE
            yield f"event: {event_type}\ndata: {json.dumps(data)}\n\n"

    except asyncio.CancelledError:
        # Client disconnected
        yield f"event: cancelled\ndata: {{}}\n\n"
    except Exception as e:
        # Send error event
        yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"


def format_token_event(content: str) -> dict[str, Any]:
    """Format a token event for SSE streaming."""
    return {
        "event": "token",
        "data": {"content": content}
    }


def format_done_event(
    finish_reason: str = "stop",
    usage: dict[str, int] | None = None
) -> dict[str, Any]:
    """Format a completion event for SSE streaming."""
    data = {"finish_reason": finish_reason}
    if usage:
        data["usage"] = usage
    return {
        "event": "done",
        "data": data
    }


def format_error_event(error: str, code: str = "UNKNOWN_ERROR") -> dict[str, Any]:
    """Format an error event for SSE streaming."""
    return {
        "event": "error",
        "data": {"error": error, "code": code}
    }
