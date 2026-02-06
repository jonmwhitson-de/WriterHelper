"""Project database model."""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from .document import Document
    from .lore import LoreEntry


class ProjectBase(SQLModel):
    """Base project fields."""

    name: str = Field(index=True, min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=2000)
    genre: Optional[str] = Field(default=None, max_length=100)
    target_word_count: Optional[int] = Field(default=None, ge=0)


class Project(ProjectBase, table=True):
    """Project database model."""

    __tablename__ = "projects"

    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    documents: list["Document"] = Relationship(
        back_populates="project",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
    lore_entries: list["LoreEntry"] = Relationship(
        back_populates="project",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class ProjectCreate(ProjectBase):
    """Schema for creating a project."""

    pass


class ProjectUpdate(SQLModel):
    """Schema for updating a project."""

    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=2000)
    genre: Optional[str] = Field(default=None, max_length=100)
    target_word_count: Optional[int] = Field(default=None, ge=0)


class ProjectRead(ProjectBase):
    """Schema for reading a project."""

    id: str
    created_at: datetime
    updated_at: datetime


class ProjectStats(SQLModel):
    """Project statistics."""

    id: str
    name: str
    document_count: int
    lore_count: int
    total_word_count: int
