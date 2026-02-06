# Lore Expansion

Expand the {{ lore_type }} entry into a complete lore document.

{% if project_pitch %}
## Project Context
{{ project_pitch }}
{% endif %}

{% if constraints %}
## World Constraints
{{ constraints }}
{% endif %}

{% if existing_lore %}
## Related Lore
{% for entry in existing_lore %}
### {{ entry.name }} ({{ entry.lore_type }})
{{ entry.description }}
{% endfor %}
{% endif %}

## Entry to Expand
**Name**: {{ name }}
**Type**: {{ lore_type }}
{% if current_content %}
**Current Content**:
{{ current_content }}
{% endif %}

{% if expand_aspects %}
## Focus Areas
{{ expand_aspects | join(", ") }}
{% endif %}

## Task
Create a complete lore entry following this template:

{% if lore_type == "character" %}
# {{ name }}

## Overview
[2-3 sentences summarizing who this character is]

## Appearance
[Physical description, distinctive features, typical attire]

## Personality
[Core traits, quirks, how they come across to others]

## Backstory
[Key events that shaped them, origin, formative experiences]

## Motivations
[What drives them, their goals, what they fear]

## Relationships
[Key connections to other characters or factions]

## Secrets
[What they hide, internal contradictions, hidden depths]

## Voice
[Speech patterns, vocabulary, typical phrases]

## Story Role
[Their function in the narrative, potential arcs]
{% elif lore_type == "location" %}
# {{ name }}

## Overview
[2-3 sentences establishing the place]

## Physical Description
[Geography, architecture, atmosphere, sensory details]

## History
[How it came to be, significant past events]

## Current State
[Present conditions, who controls it, recent changes]

## Notable Features
[Landmarks, points of interest, hidden areas]

## Inhabitants
[Who lives or works here, social dynamics]

## Significance
[Why it matters to the story, what happens here]

## Secrets
[Hidden aspects, buried history, mysteries]
{% elif lore_type == "magic_rule" %}
# {{ name }}

## Rule Statement
[Clear, concise statement of the rule]

## How It Works
[Mechanics, process, what happens when used]

## Costs & Limitations
[What it requires, restrictions, drawbacks]

## Known Exploits
[Clever uses, loopholes, edge cases]

## In-World Examples
[How characters use this, historical examples]

## Narrative Purpose
[Why this rule exists for the story, what conflicts it enables]
{% else %}
# {{ name }}

## Overview
[2-3 sentences introducing this {{ lore_type }}]

## Details
[Comprehensive description]

## History/Origin
[How it came to be]

## Significance
[Why it matters to the story]

## Connections
[How it relates to other lore elements]

## Notes
[Additional relevant information]
{% endif %}

Output only the completed lore document in markdown format.
