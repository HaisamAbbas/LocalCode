from __future__ import annotations

import asyncio
import logging
import os
from pathlib import Path
from typing import Any, List, Optional, Union

from langgraph.prebuilt import create_react_agent
from langchain_core.tools import BaseTool
from langgraph.checkpoint.memory import MemorySaver
from ..agent.state import DeepAgentState
from ..agent.subagents import SubAgent, create_task_tool
from ..config_core import get_model
from ..mcp_loader import get_mcp_tools

logger = logging.getLogger(__name__)


def _make_checkpointer(db_path: Optional[Path] = None) -> Any:
    """Create the best available checkpointer.

    Tries ``SqliteSaver`` for disk-backed persistence when *db_path* is
    provided. Falls back gracefully to the in-memory ``MemorySaver`` if
    the ``langgraph-checkpoint-sqlite`` extra is not installed or if the
    database cannot be opened.
    """
    if db_path is not None:
        try:
            from langgraph.checkpoint.sqlite import SqliteSaver  # type: ignore[import-untyped]

            db_path.parent.mkdir(parents=True, exist_ok=True)
            conn = __import__("sqlite3").connect(str(db_path), check_same_thread=False)
            saver = SqliteSaver(conn)
            logger.info("Using SQLite checkpointer at %s", db_path)
            return saver
        except Exception as exc:  # pragma: no cover
            logger.warning(
                "SQLite checkpointer unavailable (%s); falling back to in-memory. "
                "Install langgraph-checkpoint-sqlite for persistence.",
                exc,
            )
    return MemorySaver()

from ..tools.fs_local import (
    make_delete_file_tool,
    make_edit_by_diff_tool,
    make_list_dir_tool,
    make_read_file_tool,
    make_write_file_tool,
)
from ..tools.mermaid import make_mermaid_tools
from ..tools.planner import write_todos, append_todo, update_todo_status, clear_todos
from ..tools.processor import make_process_multimodal_tool
from ..tools.shell import make_run_cmd_tool
from ..tools.script_exec import make_script_exec_tool
from ..tools.search import make_glob_tool, make_grep_tool
from ..static_values import BASE_DEEP_SUFFIX
from ..workflows.base_system import BASE_SYSTEM
from .utils import load_LOCALCODE_context


try:
    from langchain_tavily import TavilySearch
except Exception:
    TavilySearch = None

async def _load_dynamic_tools(project_dir: Path, model, apply: bool, test_cmd: Optional[str]) -> List[BaseTool]:
    tools: List[BaseTool] = [
        make_glob_tool(str(project_dir)),
        make_grep_tool(str(project_dir)),
        make_list_dir_tool(str(project_dir)),
        make_read_file_tool(str(project_dir)),
        make_edit_by_diff_tool(str(project_dir), apply),
        make_write_file_tool(str(project_dir), apply),
        make_delete_file_tool(str(project_dir), apply),
        make_run_cmd_tool(str(project_dir), apply, test_cmd),
        make_script_exec_tool(str(project_dir), apply),
        make_process_multimodal_tool(str(project_dir), model),
        write_todos,
        append_todo,
        update_todo_status,
        clear_todos
        ]
    tools.extend(await get_mcp_tools(project_dir))

    if TavilySearch and os.getenv("TAVILY_API_KEY"):
        try:
            tools.append(
                TavilySearch(
                    max_results=5,
                    topic="general",
                    description=(
                        "Use TavilySearch for internet or websearch to answer questions "
                        "that require up-to-date information from the web. "
                        "Best for research, current events, general knowledge, news etc."
                    ),
                )
            )
        except Exception as e:
            print(f"[LocalCode] Tavily disabled (reason: {e})")

    tools.extend(make_mermaid_tools(str(project_dir)))
    return tools


def create_deep_agent(
    *,
    provider: str,
    project_dir: Path,
    instructions: Optional[str] = None,
    subagents: Optional[List[SubAgent]] = None,
    apply: bool = False,
    test_cmd: Optional[str] = None,
    state_schema=DeepAgentState,
    checkpointer: Optional[Any] = None,
    db_path: Optional[Path] = None,
    llm: Optional[Any] = None,
):
    """Create a Deep Agent using LangGraph ``create_react_agent``.

    This creates a LangGraph-based agent for complex, multi-step tasks.

    Args:
        provider: LLM provider ("anthropic", "gemini", "openai", "ollama")
        project_dir: Root directory for filesystem operations
        instructions: Optional system prompt customisation
        subagents: Optional list of sub-agents for specialised tasks
        apply: Whether to write changes to disk
        test_cmd: Optional test command to run
        state_schema: TypedDict schema for agent state (default: DeepAgentState)
        checkpointer: Optional pre-built checkpointer instance.  When ``None``
            a ``SqliteSaver`` (disk-backed) is created at *db_path* if the
            package is installed, otherwise an in-memory ``MemorySaver`` is used.
        db_path: Path to SQLite database for persistent memory.  Only used
            when *checkpointer* is ``None``.
        llm: Optional pre-configured LLM instance

    Returns:
        Compiled agent supporting persistence, streaming, and multi-agent
        coordination.
    """
    model = llm or get_model(provider)
    project_context = load_LOCALCODE_context(project_dir)
    prompt = (BASE_SYSTEM + "\n" + (instructions or "") + "\n" + BASE_DEEP_SUFFIX + project_context).strip()

    tools = asyncio.run(_load_dynamic_tools(project_dir, model, apply, test_cmd))
    task_tool = create_task_tool(tools, instructions or BASE_SYSTEM, subagents or [], model, state_schema)
    all_tools: List[Union[BaseTool, Any]] = [*tools, task_tool]

    if checkpointer is None:
        checkpointer = _make_checkpointer(db_path)

    # LangChain 1.0: Using create_react_agent from langgraph.prebuilt
    # This handles tool calling identically across all providers
    graph = create_react_agent(
        model,
        prompt=prompt,
        tools=all_tools,
        state_schema=state_schema,
        checkpointer=checkpointer,
    )
    
    # NOTE: recursion_limit must be passed at invocation time via
    # config={"recursion_limit": N} in .invoke()/.stream() calls.
    # Setting graph.config after compilation has no effect.
    return graph
