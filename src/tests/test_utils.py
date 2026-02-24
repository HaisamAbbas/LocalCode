"""Tests for localcode.tools._utils — rooted() and clip()."""
from __future__ import annotations

import os
import pytest
from pathlib import Path

from localcode.tools._utils import rooted, clip


# ── rooted() ──────────────────────────────────────────────────────────

class TestRooted:
    """Path-sandboxing correctness."""

    def test_normal_relative_path(self, tmp_project: Path):
        result = rooted(str(tmp_project), "src/main.py")
        assert result == (tmp_project / "src" / "main.py").resolve()

    def test_nested_relative(self, tmp_project: Path):
        result = rooted(str(tmp_project), "src/../README.md")
        assert result == (tmp_project / "README.md").resolve()

    def test_empty_path_returns_root(self, tmp_project: Path):
        result = rooted(str(tmp_project), "")
        assert result == tmp_project.resolve()

    def test_none_path_returns_root(self, tmp_project: Path):
        result = rooted(str(tmp_project), None)  # type: ignore[arg-type]
        assert result == tmp_project.resolve()

    def test_traversal_rejected(self, tmp_project: Path):
        with pytest.raises(ValueError, match="escapes"):
            rooted(str(tmp_project), "../../etc/passwd")

    def test_absolute_outside_rejected(self, tmp_project: Path):
        outside = str(tmp_project.parent / "evil")
        with pytest.raises(ValueError, match="escapes"):
            rooted(str(tmp_project), outside)

    def test_prefix_collision_rejected(self, tmp_path: Path):
        """Ensure /proj doesn't accidentally allow /proj_evil."""
        proj = tmp_path / "proj"
        proj.mkdir()
        evil = tmp_path / "proj_evil"
        evil.mkdir()

        with pytest.raises(ValueError, match="escapes"):
            rooted(str(proj), str(evil / "file.txt"))


# ── clip() ────────────────────────────────────────────────────────────

class TestClip:
    """Output-truncation helper."""

    def test_short_string_unchanged(self):
        s = "hello world"
        assert clip(s) == s

    def test_exact_limit_unchanged(self):
        s = "x" * 24_000
        assert clip(s) == s

    def test_over_limit_truncated(self):
        s = "x" * 30_000
        result = clip(s)
        assert result.endswith("...[truncated]...")
        assert len(result) < 30_000

    def test_custom_limit(self):
        s = "abcdefghij"
        result = clip(s, 5)
        assert result == "abcde\n...[truncated]..."
