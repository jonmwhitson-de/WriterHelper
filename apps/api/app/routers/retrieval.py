"""Retrieval API endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlmodel import Session

from app.database import get_session
from app.models.embedding import RetrievalResult
from app.services.embedding_service import get_embedding_service
from app.services.retrieval_service import RetrievalService

router = APIRouter(prefix="/retrieval", tags=["retrieval"])


class RetrievalQuery(BaseModel):
    """Query for retrieval."""

    query: str = Field(..., min_length=1)
    project_id: str
    top_k: int = Field(default=5, ge=1, le=20)
    source_types: list[str] | None = Field(
        default=None,
        description="Filter by source types: document, lore, fact"
    )


class RetrievalResponse(BaseModel):
    """Response from retrieval query."""

    results: list[RetrievalResult]
    query: str
    total: int


class IndexRebuildRequest(BaseModel):
    """Request to rebuild index."""

    project_id: str


class IndexStatus(BaseModel):
    """Index status response."""

    project_id: str
    chunk_count: int
    index_size: int


@router.post("/query", response_model=RetrievalResponse)
async def query_retrieval(
    request: RetrievalQuery,
    session: Session = Depends(get_session),
):
    """Query for relevant chunks."""
    embedding_service = get_embedding_service()

    results = embedding_service.search(
        session=session,
        project_id=request.project_id,
        query=request.query,
        top_k=request.top_k,
        source_types=request.source_types,
    )

    return RetrievalResponse(
        results=results,
        query=request.query,
        total=len(results),
    )


@router.post("/index", response_model=IndexStatus)
async def rebuild_index(
    request: IndexRebuildRequest,
    session: Session = Depends(get_session),
):
    """Trigger re-indexing for a project."""
    embedding_service = get_embedding_service()

    chunk_count = embedding_service.rebuild_project_index(
        session=session,
        project_id=request.project_id,
    )

    return IndexStatus(
        project_id=request.project_id,
        chunk_count=chunk_count,
        index_size=chunk_count,
    )


@router.get("/status/{project_id}", response_model=IndexStatus)
async def get_index_status(
    project_id: str,
    session: Session = Depends(get_session),
):
    """Get index status for a project."""
    from sqlmodel import func, select
    from app.models.embedding import EmbeddingChunk

    count = session.exec(
        select(func.count(EmbeddingChunk.id)).where(
            EmbeddingChunk.project_id == project_id
        )
    ).one()

    return IndexStatus(
        project_id=project_id,
        chunk_count=count,
        index_size=count,
    )


@router.delete("/index/{project_id}", status_code=204)
async def clear_index(
    project_id: str,
    session: Session = Depends(get_session),
):
    """Clear project index."""
    embedding_service = get_embedding_service()
    embedding_service.clear_project_index(session=session, project_id=project_id)
