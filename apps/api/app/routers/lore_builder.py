"""Lore Builder API endpoints with AI generation."""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlmodel import Session

from app.database import get_session
from app.models.lore import LoreType
from app.providers.base import GenerationRequest
from app.providers.factory import get_provider_factory
from app.prompts.loader import render_prompt
from app.utils.sse import create_sse_stream

router = APIRouter(prefix="/lore-builder", tags=["lore-builder"])


class BrainstormRequest(BaseModel):
    """Request for brainstorming lore ideas."""

    project_id: str
    lore_type: LoreType
    seed_concept: str | None = Field(None, description="Starting idea")
    constraints: str | None = Field(None, description="World constraints")
    count: int = Field(default=5, ge=1, le=10)
    use_cloud: bool = False


class ExpandRequest(BaseModel):
    """Request for expanding a lore idea."""

    project_id: str
    lore_type: LoreType
    name: str
    current_content: str = ""
    expand_aspects: list[str] | None = None
    use_cloud: bool = False


class ExtractRequest(BaseModel):
    """Request for extracting lore from text."""

    project_id: str
    source_text: str
    target_types: list[LoreType] | None = None
    use_cloud: bool = False


def create_streaming_response(generator):
    """Create SSE streaming response."""
    return StreamingResponse(
        create_sse_stream(generator),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/brainstorm")
async def brainstorm_lore(
    request: BrainstormRequest,
    session: Session = Depends(get_session),
):
    """
    Generate creative lore ideas based on type and seed concept.

    Returns SSE stream with brainstormed ideas.
    """
    factory = get_provider_factory()
    provider = await factory.get_provider(
        prefer_cloud=request.use_cloud,
        cloud_consent_given=request.use_cloud,
    )

    # Build prompt using template
    try:
        prompt = render_prompt(
            "lore_brainstorm",
            lore_type=request.lore_type.value,
            seed_concept=request.seed_concept,
            constraints=request.constraints,
            count=request.count,
        )
    except Exception:
        # Fallback if template not found
        prompt = f"""Generate {request.count} creative ideas for a {request.lore_type.value}.

{f"Starting concept: {request.seed_concept}" if request.seed_concept else ""}
{f"World constraints: {request.constraints}" if request.constraints else ""}

For each idea, provide:
### [Name/Title]
**Hook**: [One sentence that makes this interesting]
**Conflict/Tension**: [What makes this dramatic]
**Key Traits**:
- [Trait 1]
- [Trait 2]
- [Trait 3]
"""

    system_prompt = """You are a creative worldbuilding assistant.
Generate distinct, interesting lore ideas that have story potential.
Each idea should be specific enough to use immediately."""

    gen_request = GenerationRequest(
        prompt=prompt,
        system_prompt=system_prompt,
        max_tokens=2000,
        temperature=0.9,
    )

    return create_streaming_response(provider.generate_stream(gen_request))


@router.post("/expand")
async def expand_lore(
    request: ExpandRequest,
    session: Session = Depends(get_session),
):
    """
    Expand a lore idea into a full entry.

    Returns SSE stream with expanded content.
    """
    factory = get_provider_factory()
    provider = await factory.get_provider(
        prefer_cloud=request.use_cloud,
        cloud_consent_given=request.use_cloud,
    )

    # Build prompt using template
    try:
        prompt = render_prompt(
            "lore_expand",
            lore_type=request.lore_type.value,
            name=request.name,
            current_content=request.current_content,
            expand_aspects=request.expand_aspects,
        )
    except Exception:
        # Fallback prompt
        prompt = f"""Create a complete {request.lore_type.value} entry for: {request.name}

{f"Current content: {request.current_content}" if request.current_content else ""}

Write a comprehensive lore entry in markdown format.
Include all relevant details for this type of entry."""

    system_prompt = """You are a skilled worldbuilding writer.
Create rich, detailed lore entries that enhance storytelling.
Use markdown formatting for structure.
Be specific and avoid generic descriptions."""

    gen_request = GenerationRequest(
        prompt=prompt,
        system_prompt=system_prompt,
        max_tokens=3000,
        temperature=0.8,
    )

    return create_streaming_response(provider.generate_stream(gen_request))


@router.post("/extract")
async def extract_lore(
    request: ExtractRequest,
    session: Session = Depends(get_session),
):
    """
    Extract lore elements from source text.

    Returns SSE stream with extracted lore.
    """
    factory = get_provider_factory()
    provider = await factory.get_provider(
        prefer_cloud=request.use_cloud,
        cloud_consent_given=request.use_cloud,
    )

    target_types = request.target_types or list(LoreType)
    type_list = ", ".join(t.value for t in target_types)

    prompt = f"""Analyze the following text and extract potential lore elements.

Text:
---
{request.source_text}
---

Look for these types of lore: {type_list}

For each element found, output in this format:

### [Name]
**Type**: [lore type]
**Description**: [Brief description extracted/inferred from text]
**Source Quote**: "[Relevant quote from the text]"

Only extract elements that are clearly present or strongly implied in the text."""

    system_prompt = """You are a careful lore extractor.
Identify worldbuilding elements in text without over-inferring.
Stick to what's actually stated or strongly implied.
Provide source quotes for verification."""

    gen_request = GenerationRequest(
        prompt=prompt,
        system_prompt=system_prompt,
        max_tokens=2000,
        temperature=0.5,
    )

    return create_streaming_response(provider.generate_stream(gen_request))
