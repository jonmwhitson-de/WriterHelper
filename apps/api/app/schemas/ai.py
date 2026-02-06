"""Pydantic schemas for AI assist endpoints."""

from typing import Literal

from pydantic import BaseModel, Field


class AIAssistRequest(BaseModel):
    """Base request for AI assist actions."""

    project_id: str = Field(..., description="Project ID")
    document_id: str | None = Field(None, description="Document ID for context")
    selected_text: str | None = Field(None, description="Selected text to process")
    context_before: str | None = Field(None, description="Text before selection")
    context_after: str | None = Field(None, description="Text after selection")
    cursor_position: int | None = Field(None, description="Cursor position for continue")
    instructions: str | None = Field(None, description="Optional user instructions")
    include_lore: bool = Field(True, description="Include relevant lore in context")
    lore_types: list[str] | None = Field(None, description="Filter lore types to include")
    use_cloud: bool = Field(False, description="Request cloud provider (requires consent)")


class CritiqueRequest(AIAssistRequest):
    """Request for critique action."""

    focus_areas: list[str] | None = Field(
        None,
        description="Areas to focus on: pacing, voice, clarity, dialogue, exposition"
    )


class RewriteRequest(AIAssistRequest):
    """Request for rewrite action."""

    style_instruction: str | None = Field(
        None,
        description="Style instruction: 'more lyrical', 'tighten', 'add tension'"
    )
    variant_count: int = Field(1, ge=1, le=3, description="Number of variants to generate")


class ContinueRequest(AIAssistRequest):
    """Request for continue action."""

    continuation_count: int = Field(1, ge=1, le=3, description="Number of continuations")
    paragraph_count: int = Field(1, ge=1, le=5, description="Paragraphs per continuation")


class DialogueRequest(AIAssistRequest):
    """Request for dialogue helper action."""

    character_ids: list[str] | None = Field(None, description="Character lore IDs involved")
    tone: str | None = Field(None, description="Desired tone: tense, playful, formal")


class ContinuityCheckRequest(AIAssistRequest):
    """Request for continuity check action."""

    check_scope: Literal["selection", "document", "project"] = Field(
        "selection",
        description="Scope of continuity check"
    )


class SSETokenData(BaseModel):
    """Data for SSE token events."""

    content: str


class SSEDoneData(BaseModel):
    """Data for SSE done events."""

    finish_reason: str = "stop"
    usage: dict[str, int] | None = None


class SSEErrorData(BaseModel):
    """Data for SSE error events."""

    error: str
    code: str = "UNKNOWN_ERROR"
