"""Tests for localcode.cli_components.env — helpers for .env parsing & sessions."""
from __future__ import annotations

import os
import pytest
from pathlib import Path

from localcode.cli_components.env import (
    env_template_text,
    parse_env_text,
    user_config_dir,
    global_env_path,
    _sessions_dir,
)


# ── env_template_text ─────────────────────────────────────────────────

class TestEnvTemplate:
    def test_project_scope(self):
        text = env_template_text("project")
        assert ".env - environment for LocalCode" in text
        assert "OPENAI_API_KEY" in text

    def test_global_scope(self):
        text = env_template_text("global")
        assert "Global .env" in text


# ── parse_env_text ────────────────────────────────────────────────────

class TestParseEnvText:
    def test_basic_key_value(self):
        result = parse_env_text("FOO=bar\nBAZ=123")
        assert result == {"FOO": "bar", "BAZ": "123"}

    def test_comments_ignored(self):
        result = parse_env_text("# comment\nKEY=val")
        assert result == {"KEY": "val"}

    def test_empty_value(self):
        result = parse_env_text("EMPTY=")
        assert result == {"EMPTY": ""}

    def test_blank_lines(self):
        result = parse_env_text("\n\nA=1\n\n")
        assert result == {"A": "1"}

    def test_equals_in_value(self):
        result = parse_env_text("URL=https://host?key=abc&x=1")
        assert result["URL"] == "https://host?key=abc&x=1"

    def test_continuation_backslash(self):
        text = "MULTI=first\\\nsecond"
        result = parse_env_text(text)
        assert result["MULTI"] == "first\nsecond"


# ── user_config_dir ──────────────────────────────────────────────────

class TestUserConfigDir:
    def test_override_env(self, monkeypatch, tmp_path):
        monkeypatch.setenv("LOCALCODE_CONFIG_DIR", str(tmp_path / "custom"))
        assert user_config_dir() == tmp_path / "custom"

    def test_default_not_empty(self, monkeypatch):
        monkeypatch.delenv("LOCALCODE_CONFIG_DIR", raising=False)
        d = user_config_dir()
        assert isinstance(d, Path)
        assert str(d)  # non-empty string


# ── _sessions_dir (lazy mkdir) ───────────────────────────────────────

class TestSessionsDir:
    def test_creates_directory(self, monkeypatch, tmp_path):
        monkeypatch.setenv("LOCALCODE_CONFIG_DIR", str(tmp_path / "cfg"))
        d = _sessions_dir()
        assert d.is_dir()
        assert d.name == "sessions"

    def test_idempotent(self, monkeypatch, tmp_path):
        monkeypatch.setenv("LOCALCODE_CONFIG_DIR", str(tmp_path / "cfg"))
        d1 = _sessions_dir()
        d2 = _sessions_dir()
        assert d1 == d2
