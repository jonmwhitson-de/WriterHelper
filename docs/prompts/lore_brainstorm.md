# Lore Brainstorm

Generate creative ideas for a new {{ lore_type }} entry.

{% if project_pitch %}
## Project Context
{{ project_pitch }}
{% endif %}

{% if constraints %}
## Constraints
{{ constraints }}
{% endif %}

{% if existing_lore %}
## Existing Related Lore
{% for entry in existing_lore %}
- {{ entry.name }} ({{ entry.lore_type }}): {{ entry.description }}
{% endfor %}
{% endif %}

{% if seed_concept %}
## Seed Concept
{{ seed_concept }}
{% endif %}

## Task
Generate {{ count | default(5) }} distinct ideas for a new {{ lore_type }}.

For each idea, provide:
```
### [Name/Title]
**Hook**: [One sentence that makes this interesting]
**Conflict/Tension**: [What makes this dramatic or useful for storytelling]
**Key Traits**:
- [Trait 1]
- [Trait 2]
- [Trait 3]
```

Make each idea:
- Distinct from the others and from existing lore
- Specific enough to be immediately usable
- Connected to the world's themes and constraints
- Rich with story potential
