"""Lore fact database model for continuity tracking."""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from .lore import LoreEntry


class LoreFactBase(SQLModel):
    """Base lore fact fields."""

    fact_text: str = Field(min_length=1)
    fact_type: str = Field(index=True)  # attribute, relationship, rule, event, trait
    subject: Optional[str] = Field(default=None, index=True)  # Who/what the fact is about
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    source_excerpt: Optional[str] = Field(default=None)  # Where in content it came from


class LoreFact(LoreFactBase, table=True):
    """Extracted facts from lore entries for continuity checking."""

    __tablename__ = "lore_facts"

    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
    )
    lore_entry_id: str = Field(foreign_key="lore_entries.id", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    lore_entry: "LoreEntry" = Relationship(back_populates="facts")


class LoreFactCreate(SQLModel):
    """Schema for creating a lore fact."""

    fact_text: str = Field(min_length=1)
    fact_type: str = "attribute"
    subject: Optional[str] = None
    confidence: float = 1.0
    source_excerpt: Optional[str] = None


class LoreFactRead(LoreFactBase):
    """Schema for reading a lore fact."""

    id: str
    lore_entry_id: str
    created_at: datetime
