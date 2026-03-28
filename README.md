# Shipyard

An autonomous coding agent that runs in a persistent loop, accepts natural language instructions, and makes surgical edits to any codebase. It coordinates multiple specialized AI agents (Planner, Coder, Reviewer) via LangGraph, uses anchor-based file editing with fallback matching, and traces every action through LangSmith.

## Features

- **Surgical file editing** via anchor-based search/replace with 4-tier fallback (exact, whitespace-insensitive, indentation-preserving, fuzzy)
- **Multi-agent pipeline**: Planner (GPT-5.4) -> Coder (GPT-5.3-Codex) -> Reviewer (GPT-5.4) with conditional loop
- **Persistent session state** across instructions via LangGraph checkpointing
- **Full observability** through LangSmith auto-tracing of every LLM call, tool invocation, and agent transition
- **Context management** with smart compaction and external context injection
- **Codebase intelligence** powered by tree-sitter AST parsing with PageRank ranking

## Setup Guide

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager (recommended) or pip
- Git

### Quick Start

```bash
# Clone the repository
git clone https://github.com/rohanthomas1202/shipyard-v2.git
cd shipyard-v2

# Install uv (if not installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install Python 3.12 (if not installed)
uv python install 3.12

# Create virtual environment and install
uv venv --python 3.12
source .venv/bin/activate
uv pip install -e ".[dev]"

# Verify installation
python scripts/verify_imports.py

# Configure environment
cp .env.example .env
# Edit .env with your API keys (OPENAI_API_KEY, LANGCHAIN_API_KEY)
```

### Alternative (without uv)

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python scripts/verify_imports.py
```

### Environment Variables

Copy `.env.example` to `.env` and fill in your keys:

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Yes | OpenAI API key for GPT-5.4 and GPT-5.3-Codex |
| `LANGCHAIN_API_KEY` | Yes | LangSmith API key for tracing |
| `LANGCHAIN_TRACING_V2` | Yes | Set to `true` to enable tracing |
| `LANGCHAIN_PROJECT` | No | LangSmith project name (default: `shipyard`) |

## Architecture Overview

Shipyard is organized into five layers, each with a distinct responsibility:

```
+--------------------------------------------------+
|              Interface Layer                       |
|    CLI Client  |  FastAPI Server  |  WebSocket     |
+--------------------------------------------------+
|           Orchestration Layer                      |
|  LangGraph State Machine                          |
|  Planner -> Coder -> Reviewer (conditional loop)  |
+--------------------------------------------------+
|              Tools Layer                           |
|  read_file | edit_file | create_file | list_files  |
|  search_code | run_command | web_search | map      |
+--------------------------------------------------+
|              Safety Layer                          |
|  Syntax Validation | Git Rollback | Snapshots      |
+--------------------------------------------------+
|          Observability Layer                       |
|  LangSmith Tracing | Cost Tracking | Metadata      |
+--------------------------------------------------+
```

1. **Interface** -- CLI client sends natural language instructions to the FastAPI server. The server manages persistent sessions via WebSocket connections.

2. **Orchestration** -- LangGraph state machine coordinates Planner, Coder, and Reviewer agents with typed state schema and conditional routing. The Reviewer can send work back to the Coder for revision.

3. **Tools** -- Eight tools agents use to interact with codebases: reading files, making surgical edits, creating files, listing directory contents, searching code, executing shell commands, web searching, and generating codebase maps.

4. **Safety** -- Every edit is syntax-validated before being applied. Git snapshots and in-memory file rollback provide recovery when edits break code.

5. **Observability** -- LangSmith auto-traces every LLM call, tool invocation, and agent transition. Cost tracking monitors token usage across models.

## Tech Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.12 | Runtime |
| LangGraph | >=1.1.0 | Agent orchestration (state machine, multi-agent) |
| FastAPI | >=0.135.2 | HTTP server for persistent agent loop |
| OpenAI SDK | >=2.30.0 | LLM provider (Chat Completions API) |
| GPT-5.4 | -- | Planner + Reviewer agents (1M context) |
| GPT-5.3-Codex | -- | Coder agent (agentic coding) |
| LangSmith | >=0.7.22 | Tracing + observability |
| langchain-openai | >=1.1.11 | OpenAI integration for LangGraph |
| tree-sitter | >=0.25.2 | Codebase intelligence (AST parsing) |
| rapidfuzz | >=3.14.3 | Fuzzy string matching for edit fallback |
| GitPython | >=3.1.46 | Git operations for rollback/snapshots |
| Pydantic | >=2.12.5 | Data validation and state schemas |
| httpx | >=0.27.0 | Async HTTP client |

## Project Structure

```
shipyard/
├── pyproject.toml          # Package config, dependencies, tool settings
├── README.md               # This file
├── PRESEARCH.md            # Pre-search research and architecture decisions
├── .env.example            # Environment variable template
├── scripts/
│   └── verify_imports.py   # Dependency verification script
├── shipyard/               # Main package
│   ├── __init__.py         # Package root (version: 0.1.0)
│   ├── core/               # Shared state schemas, config, utilities
│   ├── interface/          # CLI client, FastAPI server, WebSocket
│   │   └── cli.py          # CLI entry point
│   ├── orchestration/      # LangGraph state machine, agent nodes
│   ├── tools/              # Agent tools (read, edit, search, etc.)
│   ├── safety/             # Syntax validation, git rollback, snapshots
│   └── observability/      # LangSmith tracing, cost tracking
└── tests/                  # Test suite (mirrors shipyard/ structure)
    ├── test_core/
    ├── test_interface/
    ├── test_orchestration/
    ├── test_tools/
    ├── test_safety/
    └── test_observability/
```

## Documentation

- [PRESEARCH.md](PRESEARCH.md) -- Pre-search research covering Aider, SWE-Agent, and OpenCode analysis, plus architecture decision justifications (Questions 1-13)

## License

MIT
