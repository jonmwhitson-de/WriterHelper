"""SQLModel database models."""

# Import all models to ensure they're registered with SQLModel
from .document import Document
from .embedding import EmbeddingChunk
from .lore import LoreEntry
from .lore_fact import LoreFact
from .project import Project
from .settings import AppSettings

__all__ = [
    "AppSettings",
    "Document",
    "EmbeddingChunk",
    "LoreEntry",
    "LoreFact",
    "Project",
]
