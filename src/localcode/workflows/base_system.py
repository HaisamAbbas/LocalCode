"""Base system prompt shared by all agent modes.

Re-exports ``BASE_SYSTEM`` which defines the agent's core identity,
available tools, standard workflow, and behavioural rules.
"""

from __future__ import annotations

from ..static_values import BASE_SYSTEM

__all__ = ["BASE_SYSTEM"]
