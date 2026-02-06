# Fiction Rewrite

Rewrite the following text while preserving the author's voice and intent.

{% if facts %}
## Established Facts (Must Be Consistent)
{% for fact in facts %}
- {{ fact.subject }}: {{ fact.fact_text }}
{% endfor %}
{% endif %}

{% if snippets %}
## Relevant World Context
{% for snippet in snippets %}
### {{ snippet.source_name }}
{{ snippet.text }}
{% endfor %}
{% endif %}

{% if recent_context %}
## Text Before Selection
{{ recent_context }}
{% endif %}

## Text to Rewrite
{{ selection }}

{% if user_instruction %}
## Rewrite Instructions
{{ user_instruction }}
{% endif %}

## Task
Rewrite the selected text following any instructions provided.

Requirements:
- Maintain the same narrative voice and style
- Preserve the same tense and point of view
- Keep character voices consistent
- Ensure continuity with established facts
- Match the surrounding context's tone and pacing

Output only the rewritten prose. No explanations, no meta-commentary, no labels.
