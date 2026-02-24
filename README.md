<h1 align="center">LocalCode</h1>

<p align="center">
  <strong>The agentic coding CLI that unifies every LLM.</strong><br/>
  Gemini · Claude · OpenAI · Ollama — one tool, zero context-switching.
</p>

<p align="center">
  <a href="https://pypi.org/project/localcode/"><img src="https://badge.fury.io/py/localcode.svg" alt="PyPI version" /></a>
  <a href="https://pepy.tech/project/localcode"><img src="https://static.pepy.tech/personalized-badge/localcode?period=total&units=international_system&left_color=black&right_color=green&left_text=downloads" alt="Downloads" /></a>
  <img src="https://img.shields.io/pypi/pyversions/localcode.svg" alt="Python" />
  <a href="https://github.com/zamalali/localcode/blob/main/LICENSE"><img src="https://img.shields.io/github/license/zamalali/localcode" alt="License" /></a>
  <a href="https://hub.docker.com/r/at384/localcode"><img src="https://img.shields.io/docker/pulls/at384/localcode" alt="Docker Pulls" /></a>
</p>

---

## Why LocalCode?

Most agentic CLI tools lock you into a single provider. **LocalCode doesn't.** Pick any model — or let the built-in smart router choose the best one per prompt — and get a consistent experience across chat, feature implementation, bug fixing, and codebase analysis.

| Capability | What it means |
|---|---|
| **Multi-LLM** | Anthropic, Google Gemini, OpenAI, and Ollama behind one interface |
| **ReAct engine** | Fast reason-act loop for chat, reads, and targeted edits |
| **Deep engine** | Multi-agent pipeline (research → code → git) for complex tasks |
| **Smart routing** | Picks the optimal model per prompt based on cost, speed, or quality |
| **Safe by default** | Diff previews + confirmation gates before any file write |
| **MCP extensible** | Plug in external tools via Model Context Protocol |
| **Image-aware** | Analyze screenshots inline with `/img` |

---

## Quick Start

```bash
pip install localcode
```

Then simply run:

```bash
localcode
```

The interactive launcher lets you configure everything — command, engine, LLM, routing priority, autopilot, apply mode, and more — without memorizing flags.

---

## Commands

### `localcode chat`

Interactive conversation with full tool access.

```bash
localcode chat [--llm <provider>] [--mode react|deep] [--auto] [--router] [--priority balanced|cost|speed|quality] [--project-dir <path>]
```

### `localcode feature`

Plan → edit → verify workflow for new features.

```bash
localcode feature "Add dark mode toggle" --test-cmd "pytest -q" --apply
```

### `localcode fix`

Trace → pinpoint → patch → test workflow for bugs.

```bash
localcode fix "Resolve memory leak in image processor" --log error.log --test-cmd "pytest -q"
```

### `localcode analyze`

Deep analysis of architecture, data flow, or risk areas.

```bash
localcode analyze "Explain the auth module data flow"
```

### `localcode instr`

Opens `.localcode/localcode.md` for project-specific agent instructions.

```bash
localcode instr
```

<details>
<summary><strong>All CLI flags</strong></summary>

| Flag | Description |
|---|---|
| `--llm <provider>` | Force a specific provider (`anthropic`, `gemini`, `openai`, `ollama`) |
| `--mode <engine>` | `react` (default) or `deep` |
| `--auto` | Autopilot — Deep Agent runs end-to-end without prompts |
| `--apply` | Write changes to disk without confirmation |
| `--router` | Enable smart model routing |
| `--priority <p>` | Routing priority: `balanced` · `cost` · `speed` · `quality` |
| `--test-cmd <cmd>` | Command to run after changes (e.g. `pytest -q`) |
| `--log <file>` | Error log / stack trace for `fix` command |
| `--project-dir <path>` | Target project directory |
| `--verbose` | Show tool calls and internal decisions |

</details>

---

## Slash Commands

Available during any chat session:

| Command | Action |
|---|---|
| `/clear` | Clear chat history |
| `/select` | Return to interactive launcher |
| `/img <path> :: <prompt>` | Analyze an image |
| `/memory` or `/stats` | Session memory & statistics (deep mode) |
| `/env` | Create / edit environment |
| `/help` | Show help |
| `/exit` or `/quit` | End session |

---

## Architecture

```
┌─────────────────────────────────────────────┐
│               Smart Router                  │
│  (selects model by complexity / cost / …)   │
└──────────────┬──────────────────────────────┘
               │
       ┌───────┴───────┐
       ▼               ▼
  ┌─────────┐    ┌───────────┐
  │  ReAct  │    │   Deep    │
  │  Agent  │    │   Agent   │
  └─────────┘    └─────┬─────┘
                       │
            ┌──────────┼──────────┐
            ▼          ▼          ▼
      ┌──────────┐ ┌────────┐ ┌───────┐
      │ Research │ │  Code  │ │  Git  │
      │  Agent   │ │ Agent  │ │ Agent │
      └──────────┘ └────────┘ └───────┘
```

**ReAct Agent** — Lightweight reason-act loop. Best for chat, quick reads, and scoped edits.

**Deep Agent** — LangGraph-powered multi-agent pipeline for long-horizon tasks. Manages a todo list, stages edits in virtual files, and commits via a dedicated git agent.

**Deep Autopilot** — Combine `--auto` with `--test-cmd` for fully autonomous, test-gated execution.

---

## Built-in Tools

| Tool | Purpose |
|---|---|
| `list_dir` · `glob` · `grep` | Fast project navigation |
| `read_file` · `edit_by_diff` · `write_file` | Safe, reviewable file edits |
| `run_cmd` | Gated shell execution |
| `process_multimodal` | Text + image understanding |
| `write_todos` | Persistent plan items (Deep Agent) |

---

## MCP Integration

Extend LocalCode with external tools via [Model Context Protocol](https://modelcontextprotocol.io). Define servers in `~/.localcode/mcp.json` or `.localcode/mcp.json`:

```json
{
  "servers": {
    "github": { "command": "mcp-github" },
    "search": { "command": "mcp-search" }
  }
}
```

Once configured, tools are available in chat and Deep Agent plans automatically.

---

## Configuration

| File | Purpose |
|---|---|
| `.env` | API keys (`ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`, `OPENAI_API_KEY`) |
| `.localcode/localcode.md` | Project-specific agent instructions |
| `.localcode/mcp.json` | MCP server configuration |

All three can be managed from the interactive launcher — no manual editing required.

---

## Safety & Control

- **Diff previews** for every proposed change
- **Confirmation gates** before file writes and shell commands
- **`--apply`** flag for non-interactive / CI runs
- **Minimal diffs** for easy review and fast rollbacks
- **`--verbose`** to inspect every tool call and routing decision

---

## Troubleshooting

| Issue | Fix |
|---|---|
| Missing API key | Add keys to `.env` or set via the launcher's env editor |
| Slow on large repos | Use `--include-directories` to narrow scope |
| Unexpected model choice | Pass `--llm <provider>` to override the router |
| Need more debug info | Run with `--verbose` |

---

## Docker

```bash
docker pull at384/localcode
docker run -it --rm -v $(pwd):/workspace at384/localcode
```

---

## Contributing

Issues and PRs welcome. Please open an issue before submitting substantial changes. See [CONTRIBUTING.md](docs/CONTRIBUTING.md) for guidelines.

## License

[Apache 2.0](LICENSE)

## Acknowledgments

LocalCode draws inspiration from Google's Gemini CLI and Anthropic's Claude Code — unified into a single, streamlined tool.
