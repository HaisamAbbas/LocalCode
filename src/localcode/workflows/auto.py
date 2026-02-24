"""Autopilot (autonomous deep) workflow.

Provides the instruction seed for fully-autonomous execution:
the agent discovers → edits → tests → commits without user interaction.
"""

from __future__ import annotations

from ..static_values import AUTO_DEEP_INSTR

__all__ = ["AUTO_DEEP_INSTR"]
