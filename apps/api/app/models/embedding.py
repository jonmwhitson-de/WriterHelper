"""Embedding chunk database model."""

import uuid
from datetime import datetime

from sqlmodel import Field, SQLModel


class EmbeddingChunk(SQLModel, table=True):
    """Stores text chunks and their embedding references."""

    __tablename__ = "embedding_chunks"

    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
    )
    project_id: str = Field(foreign_key="projects.id", index=True)
    source_type: str = Field(index=True)  # "document" | "lore" | "fact"
    source_id: str = Field(index=True)  # ID of source entity
    source_name: str  # Title/name for display
    chunk_index: int  # Order within source
    chunk_text: str  # The actual text chunk
    faiss_index: int  # Position in FAISS index
    token_count: int
    created_at: datetime = Field(default_factory=datetime.utcnow)


class EmbeddingChunkRead(SQLModel):
    """Schema for reading embedding chunks."""

    id: str
    project_id: str
    source_type: str
    source_id: str
    source_name: str
    chunk_index: int
    chunk_text: str
    token_count: int


class RetrievalResult(SQLModel):
    """Result from retrieval query."""

    chunk_id: str
    source_type: str
    source_id: str
    source_name: str
    chunk_text: str
    score: float  # Similarity score (lower is better for L2)
