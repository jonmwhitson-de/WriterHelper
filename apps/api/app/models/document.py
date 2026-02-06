"""Document database model."""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from .project import Project


class DocumentBase(SQLModel):
    """Base document fields."""

    title: str = Field(index=True, min_length=1, max_length=255)
    content: str = Field(default="")  # TipTap JSON
    content_plain: str = Field(default="")  # Plain text for search
    parent_id: Optional[str] = Field(default=None, foreign_key="documents.id")
    sort_order: int = Field(default=0)
    is_folder: bool = Field(default=False)


class Document(DocumentBase, table=True):
    """Document database model."""

    __tablename__ = "documents"

    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
    )
    project_id: str = Field(foreign_key="projects.id", index=True)
    word_count: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    project: "Project" = Relationship(back_populates="documents")


class DocumentCreate(SQLModel):
    """Schema for creating a document."""

    title: str = Field(min_length=1, max_length=255)
    content: str = Field(default="")
    parent_id: Optional[str] = None
    is_folder: bool = False


class DocumentUpdate(SQLModel):
    """Schema for updating a document (full save)."""

    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    content: Optional[str] = None
    parent_id: Optional[str] = None
    sort_order: Optional[int] = None
    is_folder: Optional[bool] = None


class DocumentPatch(SQLModel):
    """Schema for partial update (autosave)."""

    content: Optional[str] = None
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)


class DocumentRead(DocumentBase):
    """Schema for reading a document."""

    id: str
    project_id: str
    word_count: int
    created_at: datetime
    updated_at: datetime


class DocumentTreeNode(SQLModel):
    """Document in tree format."""

    id: str
    title: str
    is_folder: bool
    sort_order: int
    word_count: int
    children: list["DocumentTreeNode"] = []


class DocumentReorder(SQLModel):
    """Schema for reordering documents."""

    parent_id: Optional[str] = None
    sort_order: int
