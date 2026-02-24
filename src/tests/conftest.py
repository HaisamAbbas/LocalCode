"""Shared test fixtures for LocalCode tests."""
from __future__ import annotations

import os
import pytest
from pathlib import Path


@pytest.fixture()
def tmp_project(tmp_path: Path) -> Path:
    """Create a minimal project directory with a few files for tool tests."""
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("print('hello')\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# Project\n", encoding="utf-8")
    return tmp_path


@pytest.fixture()
def clean_env(monkeypatch: pytest.MonkeyPatch):
    """Remove LocalCode-specific env vars so tests don't leak state."""
    for var in (
        "LOCALCODE_AUTO_APPROVE",
        "LOCALCODE_CONFIG_DIR",
        "LOCALCODE_GLOBAL_ENV",
        "LOCALCODE_OLLAMA_MODEL",
        "OLLAMA_MODEL",
        "LLM_PROVIDER",
        "GOOGLE_API_KEY",
        "GEMINI_API_KEY",
    ):
        monkeypatch.delenv(var, raising=False)
