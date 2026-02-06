"""Lore entry database model."""

import uuid
from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from .lore_fact import LoreFact
    from .project import Project


class LoreType(str, Enum):
    """Types of lore entries."""

    CHARACTER = "character"
    LOCATION = "location"
    FACTION = "faction"
    SPECIES = "species"
    ITEM = "item"
    MAGIC_RULE = "magic_rule"
    TIMELINE_EVENT = "timeline_event"
    GLOSSARY = "glossary"
    PLOT_RULE = "plot_rule"
    THEME = "theme"


LORE_TYPE_LABELS = {
    LoreType.CHARACTER: "Character",
    LoreType.LOCATION: "Location",
    LoreType.FACTION: "Faction",
    LoreType.SPECIES: "Species",
    LoreType.ITEM: "Item",
    LoreType.MAGIC_RULE: "Magic Rule",
    LoreType.TIMELINE_EVENT: "Timeline Event",
    LoreType.GLOSSARY: "Glossary",
    LoreType.PLOT_RULE: "Plot Rule",
    LoreType.THEME: "Theme",
}


class LoreEntryBase(SQLModel):
    """Base lore entry fields."""

    name: str = Field(index=True, min_length=1, max_length=255)
    lore_type: LoreType = Field(index=True)
    description: str = Field(default="", max_length=1000)
    content: str = Field(default="")  # Full content (Markdown)
    metadata_json: Optional[str] = Field(default=None)  # Type-specific metadata
    tags: Optional[str] = Field(default=None)  # Comma-separated tags


class LoreEntry(LoreEntryBase, table=True):
    """Lore entry database model."""

    __tablename__ = "lore_entries"

    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
    )
    project_id: str = Field(foreign_key="projects.id", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    project: "Project" = Relationship(back_populates="lore_entries")
    facts: list["LoreFact"] = Relationship(
        back_populates="lore_entry",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class LoreEntryCreate(SQLModel):
    """Schema for creating a lore entry."""

    name: str = Field(min_length=1, max_length=255)
    lore_type: LoreType
    description: str = Field(default="", max_length=1000)
    content: str = Field(default="")
    metadata_json: Optional[str] = None
    tags: Optional[str] = None


class LoreEntryUpdate(SQLModel):
    """Schema for updating a lore entry."""

    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)
    content: Optional[str] = None
    metadata_json: Optional[str] = None
    tags: Optional[str] = None


class LoreEntryRead(LoreEntryBase):
    """Schema for reading a lore entry."""

    id: str
    project_id: str
    created_at: datetime
    updated_at: datetime


class LoreEntryWithFacts(LoreEntryRead):
    """Lore entry with extracted facts."""

    fact_count: int = 0
