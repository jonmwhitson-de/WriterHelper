"""AI assist endpoints with SSE streaming."""

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.providers.base import GenerationRequest
from app.providers.factory import get_provider_factory
from app.schemas.ai import (
    ContinueRequest,
    ContinuityCheckRequest,
    CritiqueRequest,
    DialogueRequest,
    RewriteRequest,
)
from app.utils.sse import create_sse_stream

router = APIRouter(prefix="/ai", tags=["ai"])


def create_streaming_response(generator):
    """Create SSE streaming response with proper headers."""
    return StreamingResponse(
        create_sse_stream(generator),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        },
    )


@router.post("/critique")
async def critique_text(request: CritiqueRequest):
    """
    Critique selected text and provide structured feedback.

    Returns SSE stream with critique analysis.
    """
    if not request.selected_text:
        raise HTTPException(status_code=400, detail="selected_text is required")

    factory = get_provider_factory()
    provider = await factory.get_provider(
        prefer_cloud=request.use_cloud,
        cloud_consent_given=request.use_cloud,
    )

    # Build prompt
    focus = ", ".join(request.focus_areas) if request.focus_areas else "all aspects"
    prompt = f"""Analyze the following fiction excerpt and provide constructive critique.

Focus on: {focus}

Text to critique:
---
{request.selected_text}
---

{f"Context before: {request.context_before}" if request.context_before else ""}
{f"Context after: {request.context_after}" if request.context_after else ""}
{f"Author's notes: {request.instructions}" if request.instructions else ""}

Provide your critique in this format:

**Strengths:**
- [List what works well]

**Areas for Improvement:**
- [List specific issues with examples]

**Suggestions:**
- [Actionable recommendations]

**Continuity Notes:**
- [Any potential continuity concerns]
"""

    system_prompt = """You are an experienced fiction editor providing constructive critique.
Be specific, actionable, and encouraging. Focus on craft elements like pacing, voice, dialogue,
and narrative tension. Point out both strengths and areas for improvement."""

    gen_request = GenerationRequest(
        prompt=prompt,
        system_prompt=system_prompt,
        max_tokens=1500,
        temperature=0.7,
    )

    return create_streaming_response(provider.generate_stream(gen_request))


@router.post("/rewrite")
async def rewrite_text(request: RewriteRequest):
    """
    Rewrite selected text based on instructions.

    Returns SSE stream with rewritten variants.
    """
    if not request.selected_text:
        raise HTTPException(status_code=400, detail="selected_text is required")

    factory = get_provider_factory()
    provider = await factory.get_provider(
        prefer_cloud=request.use_cloud,
        cloud_consent_given=request.use_cloud,
    )

    style = request.style_instruction or "improve clarity and flow"
    variants = request.variant_count

    prompt = f"""Rewrite the following text. Style instruction: {style}

Original text:
---
{request.selected_text}
---

{f"Context before: {request.context_before}" if request.context_before else ""}
{f"Context after: {request.context_after}" if request.context_after else ""}
{f"Additional instructions: {request.instructions}" if request.instructions else ""}

{"Provide " + str(variants) + " different variants, labeled as Variant A, Variant B, etc." if variants > 1 else "Provide your rewritten version."}

Output only the rewritten text, no explanations or commentary."""

    system_prompt = """You are a skilled fiction writer helping to rewrite text.
Preserve the original meaning, narrative voice, and any established style.
Match the tense and point of view of the original.
Output only the rewritten prose, no meta-commentary."""

    gen_request = GenerationRequest(
        prompt=prompt,
        system_prompt=system_prompt,
        max_tokens=2000,
        temperature=0.8,
    )

    return create_streaming_response(provider.generate_stream(gen_request))


@router.post("/continue")
async def continue_text(request: ContinueRequest):
    """
    Generate continuation from cursor position.

    Returns SSE stream with continuation candidates.
    """
    context = request.context_before or request.selected_text
    if not context:
        raise HTTPException(
            status_code=400,
            detail="context_before or selected_text is required"
        )

    factory = get_provider_factory()
    provider = await factory.get_provider(
        prefer_cloud=request.use_cloud,
        cloud_consent_given=request.use_cloud,
    )

    count = request.continuation_count
    paragraphs = request.paragraph_count

    prompt = f"""Continue the following story naturally.

Story so far:
---
{context}
---

{f"Additional context: {request.instructions}" if request.instructions else ""}

Generate {paragraphs} paragraph(s) that naturally continue from where the text ends.
{"Provide " + str(count) + " different continuations, labeled as Option 1, Option 2, etc." if count > 1 else ""}

Maintain the same narrative voice, tense, and style.
Output only the continuation, no explanations."""

    system_prompt = """You are a skilled fiction writer helping to continue a story.
Match the established voice, style, pacing, and atmosphere.
Continue naturally from the last sentence without repeating it.
If characters are present, maintain their established personalities."""

    gen_request = GenerationRequest(
        prompt=prompt,
        system_prompt=system_prompt,
        max_tokens=1500,
        temperature=0.85,
    )

    return create_streaming_response(provider.generate_stream(gen_request))


@router.post("/dialogue-helper")
async def dialogue_helper(request: DialogueRequest):
    """
    Improve or generate dialogue.

    Returns SSE stream with dialogue suggestions.
    """
    if not request.selected_text:
        raise HTTPException(status_code=400, detail="selected_text is required")

    factory = get_provider_factory()
    provider = await factory.get_provider(
        prefer_cloud=request.use_cloud,
        cloud_consent_given=request.use_cloud,
    )

    tone = request.tone or "natural"

    prompt = f"""Improve the following dialogue. Target tone: {tone}

Original dialogue:
---
{request.selected_text}
---

{f"Context: {request.context_before}" if request.context_before else ""}
{f"Instructions: {request.instructions}" if request.instructions else ""}

Provide an improved version that:
- Sounds natural and distinct to each character
- Advances the scene or reveals character
- Avoids exposition dumps
- Uses subtext where appropriate

Output only the revised dialogue, no explanations."""

    system_prompt = """You are an expert at writing natural, compelling dialogue.
Each character should have a distinct voice and speech pattern.
Dialogue should do multiple things at once: reveal character, advance plot, create tension.
Avoid on-the-nose dialogue where characters state exactly what they feel."""

    gen_request = GenerationRequest(
        prompt=prompt,
        system_prompt=system_prompt,
        max_tokens=1500,
        temperature=0.8,
    )

    return create_streaming_response(provider.generate_stream(gen_request))


@router.post("/continuity-check")
async def continuity_check(request: ContinuityCheckRequest):
    """
    Check for continuity issues with established lore.

    Returns SSE stream with continuity analysis.
    """
    text = request.selected_text or request.context_before
    if not text:
        raise HTTPException(
            status_code=400,
            detail="selected_text or context_before is required"
        )

    factory = get_provider_factory()
    provider = await factory.get_provider(
        prefer_cloud=request.use_cloud,
        cloud_consent_given=request.use_cloud,
    )

    # TODO: Inject actual lore facts from retrieval
    prompt = f"""Analyze the following text for potential continuity issues.

Text to check:
---
{text}
---

{f"Additional context: {request.instructions}" if request.instructions else ""}

Check for:
1. **Internal Contradictions**: Does anything in this passage contradict itself?
2. **Character Consistency**: Do characters act according to their established traits?
3. **Timeline Issues**: Are there any timeline or sequence problems?
4. **World Rule Violations**: Does anything break established rules of the world?
5. **Minor Discrepancies**: Any small details that might be errors?

For each issue found, provide:
- The problematic text
- The nature of the issue
- Severity: CRITICAL | WARNING | NOTE
- Suggested resolution

If no issues are found, state that the text appears internally consistent."""

    system_prompt = """You are a meticulous continuity editor for fiction.
Your job is to catch inconsistencies, contradictions, and errors.
Be thorough but not overly pedantic—focus on issues that would confuse readers.
When in doubt, flag it as a NOTE for the author to review."""

    gen_request = GenerationRequest(
        prompt=prompt,
        system_prompt=system_prompt,
        max_tokens=1500,
        temperature=0.5,  # Lower temperature for more consistent analysis
    )

    return create_streaming_response(provider.generate_stream(gen_request))
