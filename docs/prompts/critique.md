# Fiction Critique

Analyze the following excerpt and provide constructive feedback.

{% if facts %}
## Established Facts
{% for fact in facts %}
- {{ fact.subject }}: {{ fact.fact_text }}
{% endfor %}
{% endif %}

{% if snippets %}
## Relevant Context
{% for snippet in snippets %}
### {{ snippet.source_name }} ({{ snippet.source_type }})
{{ snippet.text }}
{% endfor %}
{% endif %}

{% if recent_context %}
## Recent Context
{{ recent_context }}
{% endif %}

## Text to Critique
{{ selection }}

{% if user_instruction %}
## Author's Focus Areas
{{ user_instruction }}
{% endif %}

## Task
Provide a structured critique covering:

**Strengths:**
- What works well in this passage

**Areas for Improvement:**
- Specific issues with examples
- Consider: pacing, clarity, voice, dialogue, exposition, imagery

**Suggestions:**
- Actionable recommendations for revision

**Continuity Notes:**
- Any potential conflicts with established facts or context

Be encouraging but honest. Focus on craft, not personal preference.
