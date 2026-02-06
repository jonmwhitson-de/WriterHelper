"""Retrieval service for RAG context injection."""

from sqlmodel import Session, select

from app.models.embedding import RetrievalResult
from app.models.lore import LoreEntry
from app.services.embedding_service import get_embedding_service


class RetrievalService:
    """Service for retrieving relevant context for AI prompts."""

    def __init__(self, session: Session):
        self.session = session
        self.embedding_service = get_embedding_service()

    def retrieve_context(
        self,
        project_id: str,
        query: str,
        top_k: int = 5,
        include_documents: bool = True,
        include_lore: bool = True,
    ) -> dict:
        """
        Retrieve relevant context for a query.

        Args:
            project_id: Project ID
            query: Search query (usually selected text + instructions)
            top_k: Number of results per source type
            include_documents: Include document chunks
            include_lore: Include lore chunks

        Returns:
            Dictionary with 'snippets' and 'facts' lists
        """
        source_types = []
        if include_documents:
            source_types.append("document")
        if include_lore:
            source_types.extend(["lore", "fact"])

        if not source_types:
            return {"snippets": [], "facts": []}

        # Search for similar chunks
        results = self.embedding_service.search(
            session=self.session,
            project_id=project_id,
            query=query,
            top_k=top_k,
            source_types=source_types,
        )

        # Organize results
        snippets = []
        facts = []

        for result in results:
            if result.source_type == "fact":
                facts.append({
                    "source_id": result.source_id,
                    "source_name": result.source_name,
                    "fact_text": result.chunk_text,
                    "score": result.score,
                })
            else:
                snippets.append({
                    "source_type": result.source_type,
                    "source_id": result.source_id,
                    "source_name": result.source_name,
                    "text": result.chunk_text,
                    "score": result.score,
                })

        return {"snippets": snippets, "facts": facts}

    def retrieve_for_assist(
        self,
        project_id: str,
        selected_text: str,
        context_before: str | None = None,
        instructions: str | None = None,
        include_lore: bool = True,
    ) -> dict:
        """
        Retrieve context specifically for AI assist actions.

        Builds a combined query from selection, context, and instructions.

        Args:
            project_id: Project ID
            selected_text: The selected text
            context_before: Context before selection
            instructions: User instructions
            include_lore: Whether to include lore

        Returns:
            Context dictionary for prompt injection
        """
        # Build query from available text
        query_parts = []

        if selected_text:
            query_parts.append(selected_text[:500])  # Limit selection

        if context_before:
            query_parts.append(context_before[-200:])  # Last 200 chars

        if instructions:
            query_parts.append(instructions)

        query = " ".join(query_parts)

        if not query.strip():
            return {"snippets": [], "facts": []}

        return self.retrieve_context(
            project_id=project_id,
            query=query,
            top_k=6,
            include_documents=True,
            include_lore=include_lore,
        )

    def retrieve_lore_by_type(
        self,
        project_id: str,
        lore_types: list[str],
        query: str | None = None,
        top_k: int = 10,
    ) -> list[LoreEntry]:
        """
        Retrieve lore entries by type, optionally filtered by query.

        Args:
            project_id: Project ID
            lore_types: List of lore types to include
            query: Optional search query
            top_k: Maximum results

        Returns:
            List of matching lore entries
        """
        statement = select(LoreEntry).where(
            LoreEntry.project_id == project_id,
            LoreEntry.lore_type.in_(lore_types),
        )

        entries = list(self.session.exec(statement).all())

        if not query or not entries:
            return entries[:top_k]

        # If query provided, use embeddings to rank
        results = self.embedding_service.search(
            session=self.session,
            project_id=project_id,
            query=query,
            top_k=top_k * 2,
            source_types=["lore"],
        )

        # Get unique lore IDs in score order
        seen_ids = set()
        ranked_entries = []

        for result in results:
            if result.source_id not in seen_ids:
                seen_ids.add(result.source_id)
                entry = next(
                    (e for e in entries if e.id == result.source_id),
                    None
                )
                if entry and entry.lore_type in lore_types:
                    ranked_entries.append(entry)

            if len(ranked_entries) >= top_k:
                break

        return ranked_entries

    def format_context_for_prompt(self, context: dict) -> dict:
        """
        Format retrieved context for prompt injection.

        Args:
            context: Context dictionary from retrieve_context

        Returns:
            Formatted context ready for template
        """
        snippets = context.get("snippets", [])
        facts = context.get("facts", [])

        # Format snippets
        formatted_snippets = [
            {
                "source_type": s["source_type"],
                "source_name": s["source_name"],
                "text": s["text"][:500],  # Limit length
            }
            for s in snippets
        ]

        # Format facts
        formatted_facts = [
            {
                "subject": f["source_name"],
                "fact_text": f["fact_text"],
            }
            for f in facts
        ]

        return {
            "snippets": formatted_snippets,
            "facts": formatted_facts,
        }
