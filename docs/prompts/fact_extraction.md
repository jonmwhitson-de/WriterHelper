# Fact Extraction

Extract atomic facts from the lore entry for continuity tracking.

## Lore Entry
**Name**: {{ lore_name }}
**Type**: {{ lore_type }}

{{ content }}

## Task
Extract discrete, atomic facts from this lore entry. Each fact should be:
- Self-contained and understandable on its own
- Specific and verifiable
- Useful for continuity checking

Output each fact as a JSON object on its own line:

```json
{"fact": "The fact statement", "type": "attribute|relationship|rule|event|trait", "subject": "Who/what this is about", "confidence": 1.0}
```

Fact types:
- **attribute**: Physical or descriptive property (e.g., "Elena has red hair")
- **relationship**: Connection between entities (e.g., "Marcus is Elena's mentor")
- **rule**: World constraint or behavior (e.g., "Magic requires blood sacrifice")
- **event**: Something that happened (e.g., "The kingdom fell in 1042")
- **trait**: Personality or behavioral pattern (e.g., "Elena never lies")

Extract all relevant facts. Be thorough but avoid redundancy.
Output only the JSON lines, no other text.
