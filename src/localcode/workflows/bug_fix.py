"""Bug-fixing workflow.

Provides the instruction seed that specialises the agent for diagnosing
and patching bugs: parse log → grep suspects → read code → patch → test → explain.
"""

from __future__ import annotations

from ..static_values import BUGFIX_INSTR

__all__ = ["BUGFIX_INSTR", "build_bugfix_instruction"]


def build_bugfix_instruction(*, test_cmd: str | None = None) -> str:
    """Return the bug-fix instruction seed with ``{TEST_CMD}`` resolved.

    If *test_cmd* is ``None`` the placeholder is replaced with a note
    indicating that no test command was configured.
    """
    if test_cmd:
        return BUGFIX_INSTR.replace("{TEST_CMD}", test_cmd)
    return BUGFIX_INSTR.replace(
        'call run_cmd with command "{TEST_CMD}" to run it.',
        "run any available test command to verify the fix.",
    )
