"""Embedding and FAISS index management service."""

from pathlib import Path
from typing import Any

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from sqlmodel import Session, select

from app.config import settings
from app.models.embedding import EmbeddingChunk, RetrievalResult
from app.services.chunking_service import get_chunking_service


class EmbeddingService:
    """Service for managing embeddings and FAISS indices."""

    def __init__(self):
        self.model = SentenceTransformer(settings.embedding_model)
        self.dimension = settings.embedding_dimension
        self.index_dir = Path(settings.data_dir) / "faiss"
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self._indices: dict[str, faiss.Index] = {}
        self.chunking = get_chunking_service()

    def _get_index_path(self, project_id: str) -> Path:
        """Get path to FAISS index file for a project."""
        return self.index_dir / f"{project_id}.index"

    def _get_or_create_index(self, project_id: str) -> faiss.Index:
        """Get existing index or create new one."""
        if project_id not in self._indices:
            index_path = self._get_index_path(project_id)
            if index_path.exists():
                self._indices[project_id] = faiss.read_index(str(index_path))
            else:
                self._indices[project_id] = faiss.IndexFlatL2(self.dimension)
        return self._indices[project_id]

    def _save_index(self, project_id: str) -> None:
        """Save index to disk."""
        if project_id in self._indices:
            faiss.write_index(
                self._indices[project_id],
                str(self._get_index_path(project_id))
            )

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        """Generate embeddings for a list of texts."""
        if not texts:
            return np.array([])
        return self.model.encode(texts, convert_to_numpy=True)

    def embed_text(self, text: str) -> np.ndarray:
        """Generate embedding for a single text."""
        return self.model.encode([text], convert_to_numpy=True)[0]

    def add_source(
        self,
        session: Session,
        project_id: str,
        source_type: str,
        source_id: str,
        source_name: str,
        text: str,
    ) -> list[EmbeddingChunk]:
        """
        Add a source to the index.

        Args:
            session: Database session
            project_id: Project ID
            source_type: Type of source (document, lore, fact)
            source_id: ID of the source
            source_name: Display name
            text: Full text content

        Returns:
            List of created embedding chunks
        """
        # Remove existing chunks for this source
        self.remove_source(session, project_id, source_type, source_id)

        # Chunk the text
        chunks = self.chunking.chunk_with_metadata(
            text, source_type, source_id, source_name
        )

        if not chunks:
            return []

        # Get embeddings
        texts = [c["text"] for c in chunks]
        embeddings = self.embed_texts(texts)

        # Get FAISS index
        index = self._get_or_create_index(project_id)
        start_idx = index.ntotal

        # Add to FAISS
        index.add(embeddings.astype("float32"))
        self._save_index(project_id)

        # Create chunk records
        chunk_records = []
        for i, chunk in enumerate(chunks):
            record = EmbeddingChunk(
                project_id=project_id,
                source_type=chunk["source_type"],
                source_id=chunk["source_id"],
                source_name=chunk["source_name"],
                chunk_index=chunk["chunk_index"],
                chunk_text=chunk["text"],
                faiss_index=start_idx + i,
                token_count=chunk["token_count"],
            )
            session.add(record)
            chunk_records.append(record)

        session.commit()
        return chunk_records

    def remove_source(
        self,
        session: Session,
        project_id: str,
        source_type: str,
        source_id: str,
    ) -> None:
        """Remove all chunks for a source and rebuild index."""
        # Delete chunk records
        statement = select(EmbeddingChunk).where(
            EmbeddingChunk.project_id == project_id,
            EmbeddingChunk.source_type == source_type,
            EmbeddingChunk.source_id == source_id,
        )
        chunks = session.exec(statement).all()

        for chunk in chunks:
            session.delete(chunk)

        session.commit()

        # Rebuild index if we deleted anything
        if chunks:
            self._rebuild_index(session, project_id)

    def search(
        self,
        session: Session,
        project_id: str,
        query: str,
        top_k: int | None = None,
        source_types: list[str] | None = None,
    ) -> list[RetrievalResult]:
        """
        Search for similar chunks.

        Args:
            session: Database session
            project_id: Project ID
            query: Search query text
            top_k: Number of results to return
            source_types: Filter by source types

        Returns:
            List of retrieval results
        """
        top_k = top_k or settings.retrieval_top_k
        index = self._get_or_create_index(project_id)

        if index.ntotal == 0:
            return []

        # Get query embedding
        query_embedding = self.embed_texts([query])

        # Search FAISS
        k = min(top_k * 2, index.ntotal)  # Get more for filtering
        distances, indices = index.search(query_embedding.astype("float32"), k)

        # Resolve chunks
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx == -1:
                continue

            # Find chunk by FAISS index
            statement = select(EmbeddingChunk).where(
                EmbeddingChunk.project_id == project_id,
                EmbeddingChunk.faiss_index == int(idx),
            )
            chunk = session.exec(statement).first()

            if not chunk:
                continue

            # Apply source type filter
            if source_types and chunk.source_type not in source_types:
                continue

            results.append(
                RetrievalResult(
                    chunk_id=chunk.id,
                    source_type=chunk.source_type,
                    source_id=chunk.source_id,
                    source_name=chunk.source_name,
                    chunk_text=chunk.chunk_text,
                    score=float(distance),
                )
            )

            if len(results) >= top_k:
                break

        return results

    def _rebuild_index(self, session: Session, project_id: str) -> None:
        """Rebuild FAISS index from all chunks."""
        # Get all chunks for project
        statement = (
            select(EmbeddingChunk)
            .where(EmbeddingChunk.project_id == project_id)
            .order_by(EmbeddingChunk.created_at)
        )
        chunks = list(session.exec(statement).all())

        # Create new index
        new_index = faiss.IndexFlatL2(self.dimension)

        if chunks:
            texts = [c.chunk_text for c in chunks]
            embeddings = self.embed_texts(texts)
            new_index.add(embeddings.astype("float32"))

            # Update FAISS index values
            for i, chunk in enumerate(chunks):
                chunk.faiss_index = i

            session.commit()

        self._indices[project_id] = new_index
        self._save_index(project_id)

    def rebuild_project_index(self, session: Session, project_id: str) -> int:
        """
        Completely rebuild index for a project.

        Returns:
            Number of chunks indexed
        """
        self._rebuild_index(session, project_id)

        # Count chunks
        statement = select(EmbeddingChunk).where(
            EmbeddingChunk.project_id == project_id
        )
        return len(session.exec(statement).all())

    def clear_project_index(self, session: Session, project_id: str) -> None:
        """Clear all embeddings for a project."""
        # Delete all chunks
        statement = select(EmbeddingChunk).where(
            EmbeddingChunk.project_id == project_id
        )
        chunks = session.exec(statement).all()

        for chunk in chunks:
            session.delete(chunk)

        session.commit()

        # Clear FAISS index
        self._indices[project_id] = faiss.IndexFlatL2(self.dimension)
        self._save_index(project_id)

        # Remove index file
        index_path = self._get_index_path(project_id)
        if index_path.exists():
            index_path.unlink()


# Global instance
_embedding_service: EmbeddingService | None = None


def get_embedding_service() -> EmbeddingService:
    """Get or create embedding service instance."""
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service
