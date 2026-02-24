"""Feature-implementation workflow.

Provides the instruction seed that specialises the agent for end-to-end
feature implementation: plan → locate → inspect → edit → verify → summarise.
"""

from __future__ import annotations

from ..static_values import FEATURE_INSTR

__all__ = ["FEATURE_INSTR", "build_feature_instruction"]


def build_feature_instruction(*, test_cmd: str | None = None) -> str:
    """Return the feature instruction seed with ``{TEST_CMD}`` resolved.

    If *test_cmd* is ``None`` the placeholder is replaced with a note
    indicating that no test command was configured.
    """
    if test_cmd:
        return FEATURE_INSTR.replace("{TEST_CMD}", test_cmd)
    return FEATURE_INSTR.replace(
        'call run_cmd with command "{TEST_CMD}" to execute it.',
        "run any available test command to verify the changes.",
    )
