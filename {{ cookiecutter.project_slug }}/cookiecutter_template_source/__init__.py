{% import '.cookiecutter_includes/license/__init__.j2' as license_macros with context %}
{{- license_macros.license_header.create(
	cookiecutter.license,
	cookiecutter.copyright,
	cookiecutter.project_slug,
	file_name='__init__.py',
	comment_style='hash') }}
"""Resolve the template source directory during hook rendering."""

from pathlib import Path

from jinja2 import Environment
from jinja2.ext import Extension


def template_source_path() -> str:
    """Return the absolute source directory while the hook is rendered."""
    return str(Path.cwd().resolve())


class TemplateSourceExtension(Extension):
    """Make the source directory available to the rendered hook."""

    def __init__(self, environment: Environment) -> None:
        super().__init__(environment)
        environment.globals["template_source_path"] = template_source_path
