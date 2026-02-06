# Continuity Check

Analyze the text for potential continuity issues with established facts.

## Established Facts
{% if facts %}
{% for fact in facts %}
- [{{ fact.fact_type }}] {{ fact.subject }}: {{ fact.fact_text }} (confidence: {{ fact.confidence }})
{% endfor %}
{% else %}
No established facts available. Check for internal consistency only.
{% endif %}

{% if snippets %}
## Relevant Lore Entries
{% for snippet in snippets %}
### {{ snippet.source_name }} ({{ snippet.source_type }})
{{ snippet.text }}
{% endfor %}
{% endif %}

## Text to Check
{{ selection }}

{% if recent_context %}
## Surrounding Context
{{ recent_context }}
{% endif %}

## Task
Analyze for continuity issues:

1. **Contradictions**: Direct conflicts with established facts
2. **Character Inconsistencies**: Behavior that contradicts established traits
3. **Timeline Issues**: Sequence or timing problems
4. **World Rule Violations**: Breaking established rules
5. **Minor Discrepancies**: Small details that may be errors

For each issue, provide:
```
**Issue**: [Brief description]
**Severity**: CRITICAL | WARNING | NOTE
**In Text**: "[Quote the problematic text]"
**Conflicts With**: [The established fact or context]
**Suggestion**: [How to resolve]
```

If no issues found, state: "No continuity issues detected. The text appears consistent with established facts."
