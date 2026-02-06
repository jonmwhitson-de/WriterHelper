"""Document API endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from sqlmodel import Session

from app.database import get_session
from app.models.document import (
    DocumentCreate,
    DocumentPatch,
    DocumentRead,
    DocumentReorder,
    DocumentTreeNode,
    DocumentUpdate,
)
from app.services.document_service import DocumentService

router = APIRouter(tags=["documents"])


def get_document_service(session: Session = Depends(get_session)) -> DocumentService:
    return DocumentService(session)


@router.get(
    "/projects/{project_id}/documents",
    response_model=list[DocumentTreeNode],
)
async def list_documents(
    project_id: str,
    service: DocumentService = Depends(get_document_service),
):
    """List all documents for a project as a tree."""
    return service.get_document_tree(project_id)


@router.post(
    "/projects/{project_id}/documents",
    response_model=DocumentRead,
    status_code=201,
)
async def create_document(
    project_id: str,
    data: DocumentCreate,
    service: DocumentService = Depends(get_document_service),
):
    """Create a new document."""
    return service.create_document(project_id, data)


@router.get(
    "/projects/{project_id}/documents/{document_id}",
    response_model=DocumentRead,
)
async def get_document(
    project_id: str,
    document_id: str,
    service: DocumentService = Depends(get_document_service),
):
    """Get a document by ID."""
    document = service.get_document(document_id)
    if not document or document.project_id != project_id:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.put(
    "/projects/{project_id}/documents/{document_id}",
    response_model=DocumentRead,
)
async def update_document(
    project_id: str,
    document_id: str,
    data: DocumentUpdate,
    service: DocumentService = Depends(get_document_service),
):
    """Update a document (full save)."""
    document = service.get_document(document_id)
    if not document or document.project_id != project_id:
        raise HTTPException(status_code=404, detail="Document not found")

    updated = service.update_document(document_id, data)
    return updated


@router.patch(
    "/projects/{project_id}/documents/{document_id}",
    response_model=DocumentRead,
)
async def patch_document(
    project_id: str,
    document_id: str,
    data: DocumentPatch,
    service: DocumentService = Depends(get_document_service),
):
    """Partial update for autosave."""
    document = service.get_document(document_id)
    if not document or document.project_id != project_id:
        raise HTTPException(status_code=404, detail="Document not found")

    updated = service.patch_document(document_id, data)
    return updated


@router.delete(
    "/projects/{project_id}/documents/{document_id}",
    status_code=204,
)
async def delete_document(
    project_id: str,
    document_id: str,
    service: DocumentService = Depends(get_document_service),
):
    """Delete a document."""
    document = service.get_document(document_id)
    if not document or document.project_id != project_id:
        raise HTTPException(status_code=404, detail="Document not found")

    service.delete_document(document_id)


@router.post(
    "/projects/{project_id}/documents/{document_id}/reorder",
    response_model=DocumentRead,
)
async def reorder_document(
    project_id: str,
    document_id: str,
    data: DocumentReorder,
    service: DocumentService = Depends(get_document_service),
):
    """Reorder a document in the tree."""
    document = service.get_document(document_id)
    if not document or document.project_id != project_id:
        raise HTTPException(status_code=404, detail="Document not found")

    updated = service.reorder_document(document_id, data)
    return updated


@router.get(
    "/projects/{project_id}/documents/{document_id}/export",
    response_class=PlainTextResponse,
)
async def export_document(
    project_id: str,
    document_id: str,
    service: DocumentService = Depends(get_document_service),
):
    """Export document as markdown."""
    document = service.get_document(document_id)
    if not document or document.project_id != project_id:
        raise HTTPException(status_code=404, detail="Document not found")

    # Return plain text content
    # In a full implementation, convert TipTap JSON to Markdown
    return PlainTextResponse(
        content=f"# {document.title}\n\n{document.content_plain}",
        media_type="text/markdown",
        headers={
            "Content-Disposition": f'attachment; filename="{document.title}.md"'
        },
    )
