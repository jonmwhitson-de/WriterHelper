"""Lore API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session

from app.database import get_session
from app.models.lore import (
    LoreEntryCreate,
    LoreEntryRead,
    LoreEntryUpdate,
    LoreEntryWithFacts,
    LoreType,
)
from app.models.lore_fact import LoreFactRead
from app.services.lore_service import LoreService

router = APIRouter(tags=["lore"])


def get_lore_service(session: Session = Depends(get_session)) -> LoreService:
    return LoreService(session)


@router.get(
    "/projects/{project_id}/lore",
    response_model=list[LoreEntryWithFacts],
)
async def list_lore(
    project_id: str,
    lore_type: LoreType | None = None,
    tag: str | None = None,
    search: str | None = None,
    service: LoreService = Depends(get_lore_service),
):
    """List lore entries with optional filters."""
    return service.list_lore(
        project_id=project_id,
        lore_type=lore_type,
        tag=tag,
        search=search,
    )


@router.post(
    "/projects/{project_id}/lore",
    response_model=LoreEntryRead,
    status_code=201,
)
async def create_lore(
    project_id: str,
    data: LoreEntryCreate,
    service: LoreService = Depends(get_lore_service),
):
    """Create a new lore entry."""
    return service.create_lore(project_id, data)


@router.get(
    "/projects/{project_id}/lore/types",
)
async def get_lore_type_stats(
    project_id: str,
    service: LoreService = Depends(get_lore_service),
):
    """Get count of lore entries by type."""
    return service.get_lore_types_stats(project_id)


@router.get(
    "/projects/{project_id}/lore/search",
    response_model=list[LoreEntryRead],
)
async def search_lore(
    project_id: str,
    query: str = Query(..., min_length=1),
    lore_types: list[LoreType] | None = Query(default=None),
    top_k: int = Query(default=10, ge=1, le=50),
    service: LoreService = Depends(get_lore_service),
):
    """Search lore entries using semantic search."""
    return service.search_lore(
        project_id=project_id,
        query=query,
        lore_types=lore_types,
        top_k=top_k,
    )


@router.get(
    "/lore/{lore_id}",
    response_model=LoreEntryWithFacts,
)
async def get_lore(
    lore_id: str,
    service: LoreService = Depends(get_lore_service),
):
    """Get a lore entry by ID."""
    entry = service.get_lore_with_facts(lore_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Lore entry not found")
    return entry


@router.put(
    "/lore/{lore_id}",
    response_model=LoreEntryRead,
)
async def update_lore(
    lore_id: str,
    data: LoreEntryUpdate,
    service: LoreService = Depends(get_lore_service),
):
    """Update a lore entry."""
    entry = service.update_lore(lore_id, data)
    if not entry:
        raise HTTPException(status_code=404, detail="Lore entry not found")
    return entry


@router.delete(
    "/lore/{lore_id}",
    status_code=204,
)
async def delete_lore(
    lore_id: str,
    service: LoreService = Depends(get_lore_service),
):
    """Delete a lore entry."""
    if not service.delete_lore(lore_id):
        raise HTTPException(status_code=404, detail="Lore entry not found")


@router.get(
    "/lore/{lore_id}/facts",
    response_model=list[LoreFactRead],
)
async def get_lore_facts(
    lore_id: str,
    service: LoreService = Depends(get_lore_service),
):
    """Get extracted facts for a lore entry."""
    entry = service.get_lore(lore_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Lore entry not found")
    return service.get_facts(lore_id)
