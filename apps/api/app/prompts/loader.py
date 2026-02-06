"""Prompt template loader using Jinja2."""

from functools import lru_cache
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, TemplateNotFound

from app.config import settings


class PromptLoader:
    """Load and render prompt templates from files."""

    def __init__(self, prompts_dir: str | Path):
        self.prompts_dir = Path(prompts_dir)
        self.env = Environment(
            loader=FileSystemLoader(str(self.prompts_dir)),
            autoescape=False,  # Prompts are text, not HTML
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def render(self, template_name: str, **kwargs: Any) -> str:
        """
        Render a prompt template with the given variables.

        Args:
            template_name: Name of the template file (without extension)
            **kwargs: Variables to pass to the template

        Returns:
            Rendered prompt string

        Raises:
            TemplateNotFound: If template doesn't exist
        """
        # Try .md first, then .prompt, then .txt
        for ext in [".md", ".prompt", ".txt"]:
            try:
                template = self.env.get_template(f"{template_name}{ext}")
                return template.render(**kwargs)
            except TemplateNotFound:
                continue

        raise TemplateNotFound(template_name)

    def get_template_content(self, template_name: str) -> str:
        """Get raw template content without rendering."""
        for ext in [".md", ".prompt", ".txt"]:
            path = self.prompts_dir / f"{template_name}{ext}"
            if path.exists():
                return path.read_text()

        raise FileNotFoundError(f"Template not found: {template_name}")

    def list_templates(self) -> list[str]:
        """List all available template names."""
        templates = []
        for ext in [".md", ".prompt", ".txt"]:
            templates.extend(
                p.stem for p in self.prompts_dir.glob(f"*{ext}")
            )
        return sorted(set(templates))


@lru_cache
def get_prompt_loader() -> PromptLoader:
    """Get cached prompt loader instance."""
    return PromptLoader(settings.prompts_dir)


def render_prompt(template_name: str, **kwargs: Any) -> str:
    """Convenience function to render a prompt template."""
    loader = get_prompt_loader()
    return loader.render(template_name, **kwargs)
