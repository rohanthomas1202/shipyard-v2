<!-- GSD:project-start source:PROJECT.md -->
## Project

**Shipyard**

An autonomous coding agent that runs in a persistent loop, accepts natural language instructions, and makes surgical edits to any codebase. It coordinates multiple specialized AI agents (Planner, Coder, Reviewer) via LangGraph, uses anchor-based file editing with fallback matching, and traces every action through LangSmith. The agent is then used to rebuild the Ship app from scratch as its integration test, producing a comparative analysis of the result.

**Core Value:** The agent must reliably make targeted, surgical file edits without breaking surrounding code — everything else (multi-agent, tracing, deployment) builds on this foundation.

### Constraints

- **Tech stack**: Python + FastAPI + LangGraph + OpenAI SDK + LangSmith — locked
- **LLM provider**: OpenAI only (GPT-5.4 + GPT-5.3-Codex) — unlimited tokens available
- **Deployment**: Must be publicly accessible for final submission (Railway)
- **Deliverables**: All items in submission requirements table must be complete
- **Tracing**: Every agent run must be traceable via LangSmith — at least 2 shared trace links required
- **File editing**: Must be genuinely surgical — no full-file rewrites. This is the most scrutinized requirement.
- **No mocking**: Run against real code at all stages — no mocked responses
<!-- GSD:project-end -->

<!-- GSD:stack-start source:research/STACK.md -->
## Technology Stack

## Recommended Stack
### Core Framework
| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| Python | 3.12 | Runtime | LangGraph requires >=3.9, LangSmith requires >=3.10, tree-sitter-language-pack requires >=3.10. Python 3.12 is the stable sweet spot -- 3.13/3.14 exist but some C extensions lag behind. | HIGH |
| LangGraph | 1.1.0 | Agent orchestration (state machine, multi-agent) | Native StateGraph with typed state schema, subgraph support for multi-agent, automatic LangSmith tracing, checkpointing for persistence. This is the locked choice per project spec. | HIGH |
| langchain-openai | 1.1.11 | OpenAI model integration for LangGraph | ChatOpenAI wrapper that LangGraph nodes consume. Handles tool calling, structured output, streaming. Required bridge between LangGraph and OpenAI API. | HIGH |
| OpenAI Python SDK | 2.30.0 | Direct OpenAI API access | Used by langchain-openai under the hood. May also be used directly for Codex-specific features or Responses API calls outside LangGraph. | HIGH |
| FastAPI | 0.135.2 | HTTP server for persistent agent loop | Async-native, WebSocket support for streaming agent output, lifespan events for background agent loops. Install with `fastapi[standard]` for uvicorn + extras. | HIGH |
| Pydantic | 2.12.5 | Data validation, state schemas | FastAPI and LangGraph both depend on Pydantic v2. Use for typed agent state, API request/response models, config validation. | HIGH |
### LLM Models
| Model | API Name | Purpose | Why | Confidence |
|-------|----------|---------|-----|------------|
| GPT-5.4 | `gpt-5.4` | Planner + Reviewer agents | 1M context window, strongest reasoning. Use for planning approach, reviewing code quality, generating codebase analysis. | HIGH |
| GPT-5.3-Codex | `gpt-5.3-codex` | Coder agent | Purpose-built for agentic coding. Trained on search/replace edit formats. Best code generation quality. | HIGH |
| GPT-5.4 Mini | `gpt-5.4-mini` | Context summarization, lightweight tasks | Lower cost for tasks that don't need full reasoning power: summarizing old conversation turns, generating file listings. Consider for subagent tasks. | MEDIUM |
### Codebase Intelligence
| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| tree-sitter | 0.25.2 | AST parsing for repo mapping | Core parsing engine. Produces syntax trees for extracting function/class definitions across any language. Aider-proven approach. | HIGH |
| tree-sitter-language-pack | latest (0.4.x) | Pre-built language grammars | Replaces unmaintained `tree-sitter-languages`. Bundles grammars for Python, TypeScript, JavaScript, Go, Rust, etc. as pre-built wheels. Actively maintained. | HIGH |
### File Editing & Matching
| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| rapidfuzz | 3.14.3 | Fuzzy string matching for edit fallback chain | C++-backed, MIT-licensed. Use for the fuzzy matching tier of the search/replace fallback chain (exact -> whitespace-insensitive -> indentation-preserving -> fuzzy). Much faster than difflib for the same task. | HIGH |
| difflib (stdlib) | n/a | Sequence matching fallback | Python stdlib. Aider uses `difflib.SequenceMatcher` for fuzzy matching. Keep as secondary option behind rapidfuzz; useful for generating unified diffs for display. | HIGH |
### Tracing & Observability
| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| LangSmith SDK | 0.7.22 | Tracing, evaluation | Auto-traces LangGraph runs (every node, tool call, LLM invocation). Set `LANGCHAIN_TRACING_V2=true` + `LANGCHAIN_API_KEY`. Zero-code instrumentation with LangGraph. | HIGH |
| langgraph-checkpoint-sqlite | latest | Local state persistence | SQLite checkpointer for development. AsyncSqliteSaver for async FastAPI. Good enough for single-user agent. | HIGH |
| langgraph-checkpoint-postgres | latest | Production state persistence | PostgreSQL checkpointer for Railway deployment. AsyncPostgresSaver for production. Switch when deploying. | MEDIUM |
### Git & Version Control
| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| GitPython | 3.1.46 | Git operations for rollback/snapshots | Programmatic git add, commit, diff, reset. Use for auto-committing before edits (rollback points) and checking edit results. | HIGH |
### Infrastructure & Deployment
| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| uvicorn | latest (via fastapi[standard]) | ASGI server | Production-grade async server. Installed automatically with `fastapi[standard]`. | HIGH |
| Railway | n/a | Deployment platform | Locked per project spec. Supports Python, Postgres, environment variables. | HIGH |
| httpx | latest | HTTP client | Async HTTP client for CLI -> FastAPI communication. Also used by OpenAI SDK internally. | HIGH |
### Development Tools
| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| pytest | latest | Testing | Standard Python testing. Use `pytest-asyncio` for async test support. | HIGH |
| ruff | latest | Linting + formatting | Fast, replaces flake8 + black + isort. Single tool for code quality. | HIGH |
| python-dotenv | latest | Environment variable management | Load `.env` files for API keys (OPENAI_API_KEY, LANGCHAIN_API_KEY). | HIGH |
## Key Integration Patterns
### LangGraph + OpenAI via langchain-openai
# Planner/Reviewer: GPT-5.4 for reasoning
# Coder: GPT-5.3-Codex for code generation
### LangSmith Auto-Tracing
# Just set environment variables -- LangGraph handles the rest
### FastAPI Persistent Loop Pattern
## Alternatives Considered
| Category | Recommended | Alternative | Why Not |
|----------|-------------|-------------|---------|
| Orchestration | LangGraph | CrewAI | LangGraph gives lower-level control over state transitions. CrewAI is higher-level but less flexible for custom edit/rollback flows. Also: LangGraph auto-traces to LangSmith. |
| Orchestration | LangGraph | OpenAI Agents SDK | Locked to OpenAI ecosystem. No LangSmith integration. LangGraph's StateGraph gives explicit control over Planner->Coder->Reviewer flow. |
| Fuzzy matching | rapidfuzz | thefuzz/fuzzywuzzy | rapidfuzz is faster (C++ backend), MIT-licensed, actively maintained. thefuzz is a fork of unmaintained fuzzywuzzy. |
| Language grammars | tree-sitter-language-pack | tree-sitter-languages | tree-sitter-languages is unmaintained (last release Feb 2024). tree-sitter-language-pack is the actively maintained successor. |
| Git operations | GitPython | subprocess git calls | GitPython provides Pythonic API, handles edge cases. Raw subprocess is fragile for complex operations like partial resets. |
| HTTP framework | FastAPI | Flask | FastAPI is async-native, critical for concurrent agent operations. Flask requires WSGI workarounds for async. |
| Checkpointing | SQLite (dev) / Postgres (prod) | Redis | LangGraph has native SQLite and Postgres checkpointers. Redis would require custom implementation. |
| API approach | Chat Completions (via ChatOpenAI) | Responses API directly | ChatOpenAI wraps Chat Completions and integrates with LangGraph tracing. Responses API is newer and has benefits (40-80% better caching) but LangGraph doesn't natively support it yet. Monitor langchain-openai for Responses API support. |
## What NOT to Use
| Technology | Why Not |
|------------|---------|
| LangChain Agents (legacy) | Deprecated in favor of LangGraph. LangChain agents use LCEL chains, not state machines. LangGraph is the replacement. |
| AutoGen | Microsoft framework, different paradigm. Conversation-based multi-agent, not state-machine-based. Less control over edit/rollback flows. |
| Assistants API | OpenAI is sunsetting it in 2026. Responses API is the successor. Don't build on deprecated infrastructure. |
| tree-sitter-languages | Unmaintained since Feb 2024. Use tree-sitter-language-pack instead. |
| FuzzyWuzzy / thefuzz | Slower than rapidfuzz, GPL-licensed (fuzzywuzzy). rapidfuzz is the modern replacement. |
| SQLAlchemy (for checkpointing) | Unnecessary complexity. LangGraph's native checkpointers handle persistence. Only add SQLAlchemy if you need custom data models beyond agent state. |
| Celery / Redis queues | Overkill for single-user agent. FastAPI's async + lifespan handles the persistent loop. No need for distributed task queues. |
## Installation
# Core stack
# Codebase intelligence
# File editing support
# Git operations
# Checkpointing (pick one or both)
# Development tools
## Version Pinning Strategy
## Sources
- [LangGraph PyPI](https://pypi.org/project/langgraph/) - v1.1.0 confirmed
- [LangGraph Releases](https://github.com/langchain-ai/langgraph/releases)
- [OpenAI Python SDK PyPI](https://pypi.org/project/openai/) - v2.30.0 confirmed
- [langchain-openai PyPI](https://pypi.org/project/langchain-openai/) - v1.1.11 confirmed
- [LangSmith PyPI](https://pypi.org/project/langsmith/) - v0.7.22 confirmed
- [FastAPI PyPI](https://pypi.org/project/fastapi/) - v0.135.2 confirmed
- [tree-sitter PyPI](https://pypi.org/project/tree-sitter/) - v0.25.2 confirmed
- [tree-sitter-language-pack PyPI](https://pypi.org/project/tree-sitter-language-pack/)
- [RapidFuzz PyPI](https://pypi.org/project/RapidFuzz/) - v3.14.3 confirmed
- [GitPython PyPI](https://pypi.org/project/GitPython/) - v3.1.46 confirmed
- [Pydantic PyPI](https://pypi.org/project/pydantic/) - v2.12.5 confirmed
- [OpenAI GPT-5.4 Model Docs](https://developers.openai.com/api/docs/models/gpt-5.4)
- [OpenAI GPT-5-Codex Model Docs](https://developers.openai.com/api/docs/models/gpt-5-codex)
- [OpenAI Responses API Migration Guide](https://developers.openai.com/api/docs/guides/migrate-to-responses)
- [LangGraph Persistence Docs](https://docs.langchain.com/oss/python/langgraph/persistence)
- [LangGraph Multi-Agent Blog Post](https://blog.langchain.com/langgraph-multi-agent-workflows/)
- [Aider Edit Formats](https://aider.chat/docs/more/edit-formats.html)
<!-- GSD:stack-end -->

<!-- GSD:conventions-start source:CONVENTIONS.md -->
## Conventions

Conventions not yet established. Will populate as patterns emerge during development.
<!-- GSD:conventions-end -->

<!-- GSD:architecture-start source:ARCHITECTURE.md -->
## Architecture

Architecture not yet mapped. Follow existing patterns found in the codebase.
<!-- GSD:architecture-end -->

<!-- GSD:workflow-start source:GSD defaults -->
## GSD Workflow Enforcement

Before using Edit, Write, or other file-changing tools, start work through a GSD command so planning artifacts and execution context stay in sync.

Use these entry points:
- `/gsd:quick` for small fixes, doc updates, and ad-hoc tasks
- `/gsd:debug` for investigation and bug fixing
- `/gsd:execute-phase` for planned phase work

Do not make direct repo edits outside a GSD workflow unless the user explicitly asks to bypass it.
<!-- GSD:workflow-end -->



<!-- GSD:profile-start -->
## Developer Profile

> Profile not yet configured. Run `/gsd:profile-user` to generate your developer profile.
> This section is managed by `generate-claude-profile` -- do not edit manually.
<!-- GSD:profile-end -->
