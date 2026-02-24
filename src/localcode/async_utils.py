"""Async-in-sync execution helper.

Provides a single implementation of the pattern that runs an async
coroutine from synchronous code, handling the case where an event loop
is already running (e.g. Jupyter, async test runners, FastAPI).
"""

from __future__ import annotations

import asyncio
import threading
from typing import Any, Callable, Dict


def run_coro_sync(coro_func: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
    """Run *coro_func(\*args, \*\*kwargs)* and return its result synchronously.

    * If no event loop is running, delegates to :func:`asyncio.run`.
    * If a loop is already running, spins up a **new** loop on a daemon
      thread and blocks until it completes.

    Args:
        coro_func: An async callable (coroutine function).
        *args, **kwargs: Forwarded to *coro_func*.

    Returns:
        Whatever *coro_func* returns.

    Raises:
        Any exception raised inside *coro_func* is re-raised.
    """
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None

    if not loop or not loop.is_running():
        return asyncio.run(coro_func(*args, **kwargs))

    result_box: Dict[str, Any] = {}
    error_box: Dict[str, BaseException] = {}
    done = threading.Event()

    def _runner() -> None:
        new_loop = asyncio.new_event_loop()
        try:
            asyncio.set_event_loop(new_loop)
            result_box["value"] = new_loop.run_until_complete(coro_func(*args, **kwargs))
        except BaseException as e:
            error_box["error"] = e
        finally:
            try:
                new_loop.close()
            finally:
                done.set()

    t = threading.Thread(target=_runner, daemon=True)
    t.start()
    done.wait()
    if "error" in error_box:
        raise error_box["error"]
    return result_box.get("value")
