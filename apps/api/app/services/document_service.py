"""Document service for business logic."""

import re
from datetime import datetime

from sqlmodel import Session, select

from app.models.document import (
    Document,
    DocumentCreate,
    DocumentPatch,
    DocumentReorder,
    DocumentTreeNode,
    DocumentUpdate,
)


class DocumentService:
    """Service for document operations."""

    def __init__(self, session: Session):
        self.session = session

    def list_documents(self, project_id: str) -> list[Document]:
        """List all documents for a project."""
        statement = (
            select(Document)
            .where(Document.project_id == project_id)
            .order_by(Document.sort_order)
        )
        return list(self.session.exec(statement).all())

    def get_document_tree(self, project_id: str) -> list[DocumentTreeNode]:
        """Get documents as a tree structure."""
        documents = self.list_documents(project_id)

        # Build lookup and find roots
        doc_map: dict[str, Document] = {d.id: d for d in documents}
        children_map: dict[str | None, list[Document]] = {}

        for doc in documents:
            parent = doc.parent_id
            if parent not in children_map:
                children_map[parent] = []
            children_map[parent].append(doc)

        def build_node(doc: Document) -> DocumentTreeNode:
            children = children_map.get(doc.id, [])
            return DocumentTreeNode(
                id=doc.id,
                title=doc.title,
                is_folder=doc.is_folder,
                sort_order=doc.sort_order,
                word_count=doc.word_count,
                children=[build_node(c) for c in sorted(children, key=lambda x: x.sort_order)],
            )

        # Build tree from root documents (parent_id is None)
        roots = children_map.get(None, [])
        return [build_node(r) for r in sorted(roots, key=lambda x: x.sort_order)]

    def get_document(self, document_id: str) -> Document | None:
        """Get a document by ID."""
        return self.session.get(Document, document_id)

    def create_document(self, project_id: str, data: DocumentCreate) -> Document:
        """Create a new document."""
        # Get next sort order
        max_order = self._get_max_sort_order(project_id, data.parent_id)

        document = Document(
            project_id=project_id,
            title=data.title,
            content=data.content,
            content_plain=self._extract_plain_text(data.content),
            word_count=self._count_words(data.content),
            parent_id=data.parent_id,
            is_folder=data.is_folder,
            sort_order=max_order + 1,
        )

        self.session.add(document)
        self.session.commit()
        self.session.refresh(document)
        return document

    def update_document(self, document_id: str, data: DocumentUpdate) -> Document | None:
        """Update a document (full save)."""
        document = self.session.get(Document, document_id)
        if not document:
            return None

        update_data = data.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(document, key, value)

        # Update derived fields if content changed
        if "content" in update_data:
            document.content_plain = self._extract_plain_text(document.content)
            document.word_count = self._count_words(document.content)

        document.updated_at = datetime.utcnow()
        self.session.add(document)
        self.session.commit()
        self.session.refresh(document)
        return document

    def patch_document(self, document_id: str, data: DocumentPatch) -> Document | None:
        """Partial update for autosave."""
        document = self.session.get(Document, document_id)
        if not document:
            return None

        update_data = data.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(document, key, value)

        # Update derived fields if content changed
        if "content" in update_data:
            document.content_plain = self._extract_plain_text(document.content)
            document.word_count = self._count_words(document.content)

        document.updated_at = datetime.utcnow()
        self.session.add(document)
        self.session.commit()
        self.session.refresh(document)
        return document

    def delete_document(self, document_id: str) -> bool:
        """Delete a document."""
        document = self.session.get(Document, document_id)
        if not document:
            return False

        # Delete children first (cascade)
        self._delete_children(document_id)

        self.session.delete(document)
        self.session.commit()
        return True

    def reorder_document(self, document_id: str, data: DocumentReorder) -> Document | None:
        """Reorder a document in the tree."""
        document = self.session.get(Document, document_id)
        if not document:
            return None

        document.parent_id = data.parent_id
        document.sort_order = data.sort_order
        document.updated_at = datetime.utcnow()

        self.session.add(document)
        self.session.commit()
        self.session.refresh(document)
        return document

    def _get_max_sort_order(self, project_id: str, parent_id: str | None) -> int:
        """Get the maximum sort order for siblings."""
        statement = select(Document.sort_order).where(
            Document.project_id == project_id,
            Document.parent_id == parent_id,
        ).order_by(Document.sort_order.desc()).limit(1)

        result = self.session.exec(statement).first()
        return result if result is not None else -1

    def _delete_children(self, parent_id: str) -> None:
        """Recursively delete children."""
        statement = select(Document).where(Document.parent_id == parent_id)
        children = self.session.exec(statement).all()

        for child in children:
            self._delete_children(child.id)
            self.session.delete(child)

    def _extract_plain_text(self, content: str) -> str:
        """Extract plain text from TipTap JSON content."""
        if not content:
            return ""

        try:
            import json
            data = json.loads(content)
            return self._extract_text_from_node(data)
        except (json.JSONDecodeError, KeyError):
            # If not valid JSON, treat as plain text
            return content

    def _extract_text_from_node(self, node: dict) -> str:
        """Recursively extract text from TipTap node."""
        text_parts = []

        if node.get("type") == "text":
            text_parts.append(node.get("text", ""))

        for child in node.get("content", []):
            text_parts.append(self._extract_text_from_node(child))

        return " ".join(text_parts)

    def _count_words(self, content: str) -> int:
        """Count words in content."""
        plain_text = self._extract_plain_text(content)
        # Split on whitespace and filter empty strings
        words = [w for w in re.split(r'\s+', plain_text) if w]
        return len(words)
