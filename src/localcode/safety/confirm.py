from __future__ import annotations
import logging
import os
from rich.prompt import Confirm

logger = logging.getLogger(__name__)


def should_auto_approve() -> bool:
    """Check whether automatic approval is enabled.

    Controlled by the **LOCALCODE_AUTO_APPROVE** environment variable.
    Accepted values: ``1``, ``true``, ``yes``, ``y`` (case-insensitive).

    .. warning::

        When enabled, **all** user-confirmation prompts for file writes,
        command execution, and other destructive operations are bypassed.
        Only enable this in trusted, non-interactive environments (CI, etc.).
    """
    return os.getenv("LOCALCODE_AUTO_APPROVE", "").lower() in {"1", "true", "yes", "y"}


def confirm_action(msg: str, apply: bool) -> bool:
    """Prompt the user for confirmation, respecting *apply* and auto-approve.

    Returns ``True`` if the action should proceed.
    """
    if should_auto_approve():
        logger.debug("Auto-approved (LOCALCODE_AUTO_APPROVE): %s", msg)
        return True
    if apply:
        return True
    return Confirm.ask(msg)
