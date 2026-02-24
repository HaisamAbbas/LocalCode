"""Shared helpers for tool modules.

Centralises path-sandboxing (``rooted``) and output-clipping (``clip``)
so they are defined once and tested in one place.
"""

from __future__ import annotations

from pathlib import Path


def rooted(project_dir: str, path: str) -> Path:
    """Resolve *path* inside *project_dir* and refuse path-traversal.

    Uses :pymethod:`Path.is_relative_to` (Python 3.9+) for a correct
    check that is not fooled by prefix collisions
    (e.g. ``/proj`` vs ``/proj_evil``) or case differences on
    case-insensitive file systems.

    Raises:
        ValueError: If the resolved path escapes the project root.
    """
    p = Path(project_dir).joinpath(path or "").resolve()
    root = Path(project_dir).resolve()
    if not p.is_relative_to(root):
        raise ValueError("Path escapes project_dir")
    return p


def clip(s: str, n: int = 24_000) -> str:
    """Trim long strings for readable tool outputs."""
    return s if len(s) <= n else s[:n] + "\n...[truncated]..."
