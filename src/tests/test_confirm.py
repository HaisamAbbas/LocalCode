"""Tests for localcode.safety.confirm — auto-approve & confirm logic."""
from __future__ import annotations

import pytest

from localcode.safety.confirm import should_auto_approve, confirm_action


# ── should_auto_approve() ─────────────────────────────────────────────

class TestShouldAutoApprove:
    @pytest.mark.parametrize("value", ["1", "true", "True", "TRUE", "yes", "YES", "y", "Y"])
    def test_truthy_values(self, monkeypatch, value):
        monkeypatch.setenv("LOCALCODE_AUTO_APPROVE", value)
        assert should_auto_approve() is True

    @pytest.mark.parametrize("value", ["0", "false", "no", "n", "", "maybe", "2"])
    def test_falsy_values(self, monkeypatch, value):
        monkeypatch.setenv("LOCALCODE_AUTO_APPROVE", value)
        assert should_auto_approve() is False

    def test_unset(self, monkeypatch):
        monkeypatch.delenv("LOCALCODE_AUTO_APPROVE", raising=False)
        assert should_auto_approve() is False


# ── confirm_action() ──────────────────────────────────────────────────

class TestConfirmAction:
    def test_auto_approve_bypasses_prompt(self, monkeypatch):
        monkeypatch.setenv("LOCALCODE_AUTO_APPROVE", "1")
        assert confirm_action("delete everything?", apply=False) is True

    def test_apply_true_returns_true(self, monkeypatch):
        monkeypatch.delenv("LOCALCODE_AUTO_APPROVE", raising=False)
        assert confirm_action("overwrite file?", apply=True) is True

    def test_prompt_called_when_not_apply(self, monkeypatch):
        monkeypatch.delenv("LOCALCODE_AUTO_APPROVE", raising=False)
        monkeypatch.setattr(
            "localcode.safety.confirm.Confirm.ask",
            staticmethod(lambda msg: False),
        )
        assert confirm_action("do something?", apply=False) is False

    def test_prompt_user_says_yes(self, monkeypatch):
        monkeypatch.delenv("LOCALCODE_AUTO_APPROVE", raising=False)
        monkeypatch.setattr(
            "localcode.safety.confirm.Confirm.ask",
            staticmethod(lambda msg: True),
        )
        assert confirm_action("continue?", apply=False) is True
