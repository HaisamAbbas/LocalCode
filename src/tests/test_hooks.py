"""Tests for localcode.hooks — config parsing, rule matching, HookRunner basics."""
from __future__ import annotations

import os
import pytest
from pathlib import Path

from localcode.hooks import HookRunner, HookConfig, HookResult, _fmt, _SafeDict

# Skip entire module if PyYAML is missing
yaml = pytest.importorskip("yaml")


# ── _fmt / _SafeDict ─────────────────────────────────────────────────

class TestFmt:
    def test_basic_substitution(self):
        assert _fmt("hello {name}", {"name": "world"}) == "hello world"

    def test_missing_key_preserved(self):
        assert _fmt("{missing} ok", {}) == "{missing} ok"

    def test_none_value(self):
        assert _fmt("val={x}", {"x": None}) == "val="


# ── _parse_config ────────────────────────────────────────────────────

class TestParseConfig:
    def _runner(self, tmp_path: Path) -> HookRunner:
        return HookRunner(tmp_path)

    def test_empty_dict(self, tmp_path):
        cfg = self._runner(tmp_path)._parse_config({})
        assert isinstance(cfg, HookConfig)
        assert cfg.hooks == []

    def test_version_and_defaults(self, tmp_path):
        data = {
            "version": 2,
            "defaults": {"timeout_sec": 30, "on_error": "warn"},
        }
        cfg = self._runner(tmp_path)._parse_config(data)
        assert cfg.version == 2
        assert cfg.timeout_sec == 30
        assert cfg.on_error == "warn"

    def test_hook_rules_parsed(self, tmp_path):
        data = {
            "hooks": [
                {
                    "on": "pre_write",
                    "if_path": ["*.py"],
                    "actions": [
                        {"run": "echo lint {path}"},
                        {"deny": "blocked"},
                    ],
                }
            ]
        }
        cfg = self._runner(tmp_path)._parse_config(data)
        assert len(cfg.hooks) == 1
        rule = cfg.hooks[0]
        assert rule.on == "pre_write"
        assert rule.if_path == ["*.py"]
        assert len(rule.actions) == 2
        assert rule.actions[0].run == "echo lint {path}"
        assert rule.actions[1].deny == "blocked"


# ── _match ────────────────────────────────────────────────────────────

class TestMatch:
    def _runner(self, tmp_path: Path) -> HookRunner:
        return HookRunner(tmp_path)

    def test_event_name_must_match(self, tmp_path):
        from localcode.hooks import HookRule
        rule = HookRule(on="pre_write")
        runner = self._runner(tmp_path)
        ctx = {"path": "", "cmd": "", "language": "", "mutating": False, "apply": False, "exit_code": None}
        assert runner._match(rule, "pre_write", ctx) is True
        assert runner._match(rule, "post_write", ctx) is False

    def test_if_path_glob(self, tmp_path):
        from localcode.hooks import HookRule
        rule = HookRule(on="pre_write", if_path=["*.py", "*.js"])
        runner = self._runner(tmp_path)
        ctx = {"path": "src/main.py", "cmd": "", "language": "", "mutating": False, "apply": False, "exit_code": None}
        assert runner._match(rule, "pre_write", ctx) is True
        ctx["path"] = "notes.txt"
        assert runner._match(rule, "pre_write", ctx) is False

    def test_if_cmd_substring(self, tmp_path):
        from localcode.hooks import HookRule
        rule = HookRule(on="pre_shell", if_cmd=["npm"])
        runner = self._runner(tmp_path)
        ctx = {"path": "", "cmd": "npm install", "language": "", "mutating": False, "apply": False, "exit_code": None}
        assert runner._match(rule, "pre_shell", ctx) is True
        ctx["cmd"] = "pip install"
        assert runner._match(rule, "pre_shell", ctx) is False

    def test_if_cmd_re(self, tmp_path):
        from localcode.hooks import HookRule
        rule = HookRule(on="pre_shell", if_cmd_re=r"^git\s+push")
        runner = self._runner(tmp_path)
        ctx = {"path": "", "cmd": "git push origin main", "language": "", "mutating": False, "apply": False, "exit_code": None}
        assert runner._match(rule, "pre_shell", ctx) is True
        ctx["cmd"] = "git pull"
        assert runner._match(rule, "pre_shell", ctx) is False

    def test_when_mutating(self, tmp_path):
        from localcode.hooks import HookRule
        rule = HookRule(on="pre_write", when_mutating=True)
        runner = self._runner(tmp_path)
        ctx = {"path": "", "cmd": "", "language": "", "mutating": True, "apply": False, "exit_code": None}
        assert runner._match(rule, "pre_write", ctx) is True
        ctx["mutating"] = False
        assert runner._match(rule, "pre_write", ctx) is False


# ── fire() integration ───────────────────────────────────────────────

class TestFire:
    def _runner_with_cfg(self, tmp_path, cfg):
        """Create a HookRunner with an injected config, bypassing file reload."""
        runner = HookRunner(tmp_path)
        runner._cfg = cfg
        runner._reload_if_changed = lambda: None  # prevent file-based reset
        return runner

    def test_no_hooks_returns_allowed(self, tmp_path):
        runner = HookRunner(tmp_path)
        result = runner.fire("pre_write")
        assert result.allowed is True

    def test_deny_action_blocks(self, tmp_path):
        from localcode.hooks import HookRule, HookAction
        runner = self._runner_with_cfg(tmp_path, HookConfig(hooks=[
            HookRule(on="pre_write", actions=[HookAction(deny="nope")])
        ]))
        result = runner.fire("pre_write")
        assert result.allowed is False
        assert "nope" in result.message

    def test_deny_on_post_event_still_allowed(self, tmp_path):
        """Post-event deny adds output but doesn't block."""
        from localcode.hooks import HookRule, HookAction
        runner = self._runner_with_cfg(tmp_path, HookConfig(hooks=[
            HookRule(on="post_write", actions=[HookAction(deny="warning")])
        ]))
        result = runner.fire("post_write")
        assert result.allowed is True
        assert any("warning" in o for o in result.outputs)

    def test_set_env_action(self, tmp_path):
        """set_env action populates the local env for subsequent run actions."""
        from localcode.hooks import HookRule, HookAction
        runner = self._runner_with_cfg(tmp_path, HookConfig(hooks=[
            HookRule(
                on="pre_shell",
                actions=[
                    HookAction(set_env={"MY_VAR": "val_{cmd}"}),
                    HookAction(run="echo %MY_VAR%" if os.name == "nt" else "echo $MY_VAR"),
                ],
            )
        ]))
        result = runner.fire("pre_shell", {"cmd": "test"})
        assert result.allowed is True
