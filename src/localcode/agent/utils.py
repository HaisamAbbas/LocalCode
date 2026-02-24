"""Shared helpers for agent modules."""

from __future__ import annotations

from pathlib import Path


def load_LOCALCODE_context(project_dir: Path) -> str:
    """Read the project-specific agent instructions from ``.localcode/localcode.md``.

    Returns an empty string when the file does not exist.
    """
    ctx_file = project_dir / ".localcode" / "localcode.md"
    if ctx_file.exists():
        try:
            return "\n\n# Project Context\n" + ctx_file.read_text(encoding="utf-8")
        except Exception as e:
            return f"\n\n# Project Context\n(Error reading localcode.md: {e})"
    return ""
