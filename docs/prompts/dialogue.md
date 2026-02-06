# Dialogue Helper

Improve or generate dialogue that sounds natural and advances the story.

{% if facts %}
## Character Facts
{% for fact in facts %}
- {{ fact.subject }}: {{ fact.fact_text }}
{% endfor %}
{% endif %}

{% if snippets %}
## Character Context
{% for snippet in snippets %}
### {{ snippet.source_name }}
{{ snippet.text }}
{% endfor %}
{% endif %}

{% if recent_context %}
## Scene Context
{{ recent_context }}
{% endif %}

## Current Dialogue
{{ selection }}

{% if user_instruction %}
## Instructions
{{ user_instruction }}
{% endif %}

## Task
Revise the dialogue to be more effective.

Good dialogue should:
- Sound distinct to each character (vocabulary, rhythm, speech patterns)
- Reveal character through what is said and how
- Advance the plot or raise tension
- Use subtext—characters rarely say exactly what they mean
- Avoid exposition dumps or "as you know" syndrome
- Include natural interruptions, pauses, and reactions

Output only the revised dialogue with action beats. No explanations.
