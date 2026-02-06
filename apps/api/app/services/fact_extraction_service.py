"""Fact extraction service for lore entries."""

import json
import re
from typing import AsyncGenerator

from sqlmodel import Session, select

from app.models.lore import LoreEntry
from app.models.lore_fact import LoreFact, LoreFactCreate
from app.providers.base import GenerationRequest
from app.providers.factory import get_provider_factory
from app.prompts.loader import render_prompt
from app.services.embedding_service import get_embedding_service


class FactExtractionService:
    """Service for extracting facts from lore entries."""

    def __init__(self, session: Session):
        self.session = session
        self.embedding_service = get_embedding_service()

    async def extract_facts_stream(
        self,
        lore_entry: LoreEntry,
    ) -> AsyncGenerator[dict, None]:
        """
        Stream fact extraction from a lore entry.

        Yields events during extraction and returns extracted facts.
        """
        factory = get_provider_factory()
        provider = await factory.get_provider()

        # Build prompt
        try:
            prompt = render_prompt(
                "fact_extraction",
                lore_name=lore_entry.name,
                lore_type=lore_entry.lore_type.value,
                content=lore_entry.content or lore_entry.description,
            )
        except Exception:
            prompt = f"""Extract atomic facts from this lore entry.

Name: {lore_entry.name}
Type: {lore_entry.lore_type.value}

Content:
{lore_entry.content or lore_entry.description}

Output each fact as a JSON object on its own line:
{{"fact": "The fact statement", "type": "attribute|relationship|rule|event|trait", "subject": "{lore_entry.name}", "confidence": 1.0}}
"""

        system_prompt = """You are a fact extractor for fiction worldbuilding.
Extract discrete, atomic facts that can be used for continuity checking.
Each fact should be self-contained and verifiable.
Output only JSON lines, no other text."""

        request = GenerationRequest(
            prompt=prompt,
            system_prompt=system_prompt,
            max_tokens=2000,
            temperature=0.3,
        )

        buffer = ""
        extracted_facts = []

        async for chunk in provider.generate_stream(request):
            if chunk.get("event") == "token":
                content = chunk["data"].get("content", "")
                buffer += content
                yield chunk

                # Try to parse complete JSON lines
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    line = line.strip()

                    if line and line.startswith("{"):
                        try:
                            fact_data = json.loads(line)
                            fact = {
                                "fact_text": fact_data.get("fact", ""),
                                "fact_type": fact_data.get("type", "attribute"),
                                "subject": fact_data.get("subject", lore_entry.name),
                                "confidence": fact_data.get("confidence", 1.0),
                            }
                            extracted_facts.append(fact)
                            yield {
                                "event": "fact",
                                "data": fact,
                            }
                        except json.JSONDecodeError:
                            continue

            elif chunk.get("event") in ("done", "error"):
                yield chunk

        # Return extracted facts for saving
        yield {
            "event": "extraction_complete",
            "data": {"facts": extracted_facts},
        }

    def save_facts(
        self,
        lore_entry_id: str,
        facts: list[dict],
        replace_existing: bool = True,
    ) -> list[LoreFact]:
        """Save extracted facts to database."""
        if replace_existing:
            # Delete existing facts
            statement = select(LoreFact).where(
                LoreFact.lore_entry_id == lore_entry_id
            )
            existing = self.session.exec(statement).all()
            for fact in existing:
                self.session.delete(fact)

        # Create new facts
        saved = []
        for fact_data in facts:
            fact = LoreFact(
                lore_entry_id=lore_entry_id,
                fact_text=fact_data.get("fact_text", ""),
                fact_type=fact_data.get("fact_type", "attribute"),
                subject=fact_data.get("subject"),
                confidence=fact_data.get("confidence", 1.0),
            )
            self.session.add(fact)
            saved.append(fact)

        self.session.commit()

        # Index facts for retrieval
        entry = self.session.get(LoreEntry, lore_entry_id)
        if entry:
            self._index_facts(entry, saved)

        return saved

    def _index_facts(self, lore_entry: LoreEntry, facts: list[LoreFact]) -> None:
        """Index facts for semantic retrieval."""
        for fact in facts:
            text = f"{fact.subject}: {fact.fact_text}"
            self.embedding_service.add_source(
                session=self.session,
                project_id=lore_entry.project_id,
                source_type="fact",
                source_id=fact.id,
                source_name=lore_entry.name,
                text=text,
            )

    def get_relevant_facts(
        self,
        project_id: str,
        query: str,
        top_k: int = 10,
    ) -> list[LoreFact]:
        """Get facts relevant to a query using semantic search."""
        results = self.embedding_service.search(
            session=self.session,
            project_id=project_id,
            query=query,
            top_k=top_k,
            source_types=["fact"],
        )

        fact_ids = [r.source_id for r in results]
        if not fact_ids:
            return []

        statement = select(LoreFact).where(LoreFact.id.in_(fact_ids))
        return list(self.session.exec(statement).all())
