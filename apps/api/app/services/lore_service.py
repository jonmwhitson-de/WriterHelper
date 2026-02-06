"""Lore service for business logic."""

from datetime import datetime

from sqlmodel import Session, func, select

from app.models.lore import (
    LoreEntry,
    LoreEntryCreate,
    LoreEntryUpdate,
    LoreEntryWithFacts,
    LoreType,
)
from app.models.lore_fact import LoreFact
from app.services.embedding_service import get_embedding_service


class LoreService:
    """Service for lore operations."""

    def __init__(self, session: Session):
        self.session = session
        self.embedding_service = get_embedding_service()

    def list_lore(
        self,
        project_id: str,
        lore_type: LoreType | None = None,
        tag: str | None = None,
        search: str | None = None,
    ) -> list[LoreEntryWithFacts]:
        """List lore entries with optional filters."""
        statement = select(LoreEntry).where(LoreEntry.project_id == project_id)

        if lore_type:
            statement = statement.where(LoreEntry.lore_type == lore_type)

        if tag:
            statement = statement.where(LoreEntry.tags.contains(tag))

        if search:
            statement = statement.where(
                LoreEntry.name.icontains(search) |
                LoreEntry.description.icontains(search)
            )

        statement = statement.order_by(LoreEntry.name)
        entries = list(self.session.exec(statement).all())

        # Add fact counts
        result = []
        for entry in entries:
            fact_count = self.session.exec(
                select(func.count(LoreFact.id)).where(
                    LoreFact.lore_entry_id == entry.id
                )
            ).one()

            result.append(
                LoreEntryWithFacts(
                    **entry.model_dump(),
                    fact_count=fact_count,
                )
            )

        return result

    def get_lore(self, lore_id: str) -> LoreEntry | None:
        """Get a lore entry by ID."""
        return self.session.get(LoreEntry, lore_id)

    def get_lore_with_facts(self, lore_id: str) -> LoreEntryWithFacts | None:
        """Get a lore entry with fact count."""
        entry = self.session.get(LoreEntry, lore_id)
        if not entry:
            return None

        fact_count = self.session.exec(
            select(func.count(LoreFact.id)).where(
                LoreFact.lore_entry_id == lore_id
            )
        ).one()

        return LoreEntryWithFacts(
            **entry.model_dump(),
            fact_count=fact_count,
        )

    def create_lore(self, project_id: str, data: LoreEntryCreate) -> LoreEntry:
        """Create a new lore entry."""
        entry = LoreEntry(
            project_id=project_id,
            **data.model_dump(),
        )
        self.session.add(entry)
        self.session.commit()
        self.session.refresh(entry)

        # Index for retrieval
        self._index_lore_entry(entry)

        return entry

    def update_lore(self, lore_id: str, data: LoreEntryUpdate) -> LoreEntry | None:
        """Update a lore entry."""
        entry = self.session.get(LoreEntry, lore_id)
        if not entry:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(entry, key, value)

        entry.updated_at = datetime.utcnow()
        self.session.add(entry)
        self.session.commit()
        self.session.refresh(entry)

        # Re-index for retrieval
        self._index_lore_entry(entry)

        return entry

    def delete_lore(self, lore_id: str) -> bool:
        """Delete a lore entry."""
        entry = self.session.get(LoreEntry, lore_id)
        if not entry:
            return False

        project_id = entry.project_id

        # Remove from index
        self.embedding_service.remove_source(
            session=self.session,
            project_id=project_id,
            source_type="lore",
            source_id=lore_id,
        )

        self.session.delete(entry)
        self.session.commit()
        return True

    def get_lore_types_stats(self, project_id: str) -> dict[str, int]:
        """Get count of lore entries by type."""
        statement = (
            select(LoreEntry.lore_type, func.count(LoreEntry.id))
            .where(LoreEntry.project_id == project_id)
            .group_by(LoreEntry.lore_type)
        )

        results = self.session.exec(statement).all()
        return {str(lore_type): count for lore_type, count in results}

    def search_lore(
        self,
        project_id: str,
        query: str,
        lore_types: list[LoreType] | None = None,
        top_k: int = 10,
    ) -> list[LoreEntry]:
        """Search lore entries using embeddings."""
        from app.services.retrieval_service import RetrievalService

        retrieval = RetrievalService(self.session)
        return retrieval.retrieve_lore_by_type(
            project_id=project_id,
            lore_types=[t.value for t in (lore_types or list(LoreType))],
            query=query,
            top_k=top_k,
        )

    def get_facts(self, lore_id: str) -> list[LoreFact]:
        """Get facts for a lore entry."""
        statement = select(LoreFact).where(LoreFact.lore_entry_id == lore_id)
        return list(self.session.exec(statement).all())

    def _index_lore_entry(self, entry: LoreEntry) -> None:
        """Index a lore entry for retrieval."""
        # Combine name, description, and content for indexing
        text_parts = [entry.name]
        if entry.description:
            text_parts.append(entry.description)
        if entry.content:
            text_parts.append(entry.content)

        text = "\n\n".join(text_parts)

        self.embedding_service.add_source(
            session=self.session,
            project_id=entry.project_id,
            source_type="lore",
            source_id=entry.id,
            source_name=entry.name,
            text=text,
        )
