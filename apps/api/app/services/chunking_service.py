"""Text chunking service for embedding pipeline."""

import re
from typing import Generator

import tiktoken

from app.config import settings


class ChunkingService:
    """Service for splitting text into overlapping chunks."""

    def __init__(
        self,
        chunk_size: int | None = None,
        chunk_overlap: int | None = None,
    ):
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap
        self.tokenizer = tiktoken.get_encoding("cl100k_base")

    def chunk_text(self, text: str) -> list[str]:
        """
        Split text into overlapping chunks by token count.

        Args:
            text: The text to chunk

        Returns:
            List of text chunks
        """
        if not text or not text.strip():
            return []

        tokens = self.tokenizer.encode(text)
        chunks = []

        start = 0
        while start < len(tokens):
            end = start + self.chunk_size

            # Get tokens for this chunk
            chunk_tokens = tokens[start:end]
            chunk_text = self.tokenizer.decode(chunk_tokens)

            # Clean up chunk
            chunk_text = chunk_text.strip()
            if chunk_text:
                chunks.append(chunk_text)

            # Move start with overlap
            start = end - self.chunk_overlap

            # Ensure we make progress
            if start <= 0:
                start = end

        return chunks

    def chunk_with_metadata(
        self,
        text: str,
        source_type: str,
        source_id: str,
        source_name: str,
    ) -> list[dict]:
        """
        Chunk text and include metadata.

        Args:
            text: The text to chunk
            source_type: Type of source (document, lore, fact)
            source_id: ID of the source entity
            source_name: Display name of the source

        Returns:
            List of chunk dictionaries with metadata
        """
        chunks = self.chunk_text(text)

        return [
            {
                "text": chunk,
                "source_type": source_type,
                "source_id": source_id,
                "source_name": source_name,
                "chunk_index": i,
                "token_count": len(self.tokenizer.encode(chunk)),
            }
            for i, chunk in enumerate(chunks)
        ]

    def count_tokens(self, text: str) -> int:
        """Count tokens in text."""
        if not text:
            return 0
        return len(self.tokenizer.encode(text))

    def split_into_sentences(self, text: str) -> list[str]:
        """Split text into sentences (useful for fact-level chunking)."""
        # Simple sentence splitting
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]


# Global instance
_chunking_service: ChunkingService | None = None


def get_chunking_service() -> ChunkingService:
    """Get or create chunking service instance."""
    global _chunking_service
    if _chunking_service is None:
        _chunking_service = ChunkingService()
    return _chunking_service
