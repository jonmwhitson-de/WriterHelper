# Story Continuation

Continue the story naturally from where it ends.

{% if facts %}
## Established Facts
{% for fact in facts %}
- {{ fact.subject }}: {{ fact.fact_text }}
{% endfor %}
{% endif %}

{% if snippets %}
## Relevant Lore
{% for snippet in snippets %}
### {{ snippet.source_name }} ({{ snippet.source_type }})
{{ snippet.text }}
{% endfor %}
{% endif %}

## Story So Far
{{ recent_context }}

{% if selection %}
## Last Passage
{{ selection }}
{% endif %}

{% if user_instruction %}
## Direction Notes
{{ user_instruction }}
{% endif %}

## Task
Generate a natural continuation of the story.

Requirements:
- Continue immediately from the last sentence without repeating it
- Match the established narrative voice, style, and tone
- Maintain the same tense and point of view
- Keep character behavior consistent with their established traits
- Respect world rules and established facts
- Maintain the current scene's pacing and atmosphere

Output only the continuation prose. No explanations or labels.
