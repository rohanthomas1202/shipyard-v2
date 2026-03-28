# Requirements: Shipyard

**Defined:** 2026-03-27
**Core Value:** The agent must reliably make targeted, surgical file edits without breaking surrounding code

## v1 Requirements

Requirements for the complete Shipyard agent. Each maps to roadmap phases.

### File Editing

- [ ] **EDIT-01**: Agent generates search/replace blocks to make targeted edits to specific lines or blocks without rewriting entire files
- [ ] **EDIT-02**: Agent applies 4-tier fallback matching chain: exact → whitespace-insensitive → indentation-preserving → fuzzy (rapidfuzz)
- [ ] **EDIT-03**: Agent validates syntax after every edit using language-appropriate checks (Python ast.parse, JS esprima, generic bracket matching)
- [ ] **EDIT-04**: Agent rolls back failed edits via git-based snapshots (auto-commit before edit, revert on failure)
- [ ] **EDIT-05**: Agent rolls back failed edits via in-memory file snapshots for fast retry during edit loops
- [ ] **EDIT-06**: Agent re-reads files immediately before editing to prevent stale-context SEARCH block drift
- [ ] **EDIT-07**: Agent coordinates edits across multiple files within a single task, tracking dependencies between changes
- [ ] **EDIT-08**: Agent detects non-unique anchor matches and requests more surrounding context from the LLM before applying

### Tool System

- [ ] **TOOL-01**: `read_file` tool reads file contents (full or line range) using absolute paths
- [ ] **TOOL-02**: `edit_file` tool applies anchor-based search/replace with fallback chain
- [ ] **TOOL-03**: `create_file` tool creates new files (separate from edit to prevent accidental overwrites)
- [ ] **TOOL-04**: `list_files` tool provides directory listing with glob pattern support
- [ ] **TOOL-05**: `search_code` tool searches codebase via regex with file type filtering (ripgrep-style)
- [ ] **TOOL-06**: `run_command` tool executes shell commands with configurable timeout, stdout/stderr capture, and error handling
- [ ] **TOOL-07**: `web_search` tool searches external documentation and resources for context
- [ ] **TOOL-08**: `codebase_map` tool generates tree-sitter-based repo map showing key symbols, classes, and functions
- [ ] **TOOL-09**: Tools enforce permission gating: Planner gets read-only tools, Coder gets full tool access, Reviewer gets read + execute

### Agent Orchestration

- [ ] **ORCH-01**: LangGraph state machine manages agent transitions with typed AgentState schema
- [ ] **ORCH-02**: Planner agent (GPT-5.4) analyzes task, reads relevant code, and produces step-by-step execution plan
- [ ] **ORCH-03**: Coder agent (GPT-5.3-Codex) executes plan steps using tools to read, edit, create, and test code
- [ ] **ORCH-04**: Reviewer agent (GPT-5.4) validates Coder output against plan, checks for correctness, and approves or requests rework
- [ ] **ORCH-05**: Conditional routing: if Reviewer rejects, flow returns to Coder with feedback (max 3 retries before escalating to user)
- [ ] **ORCH-06**: State schema includes: messages, task, plan, current_step, working_directory, files_in_context, codebase_map, injected_context, file_snapshots, edits_made, summary, current_agent, error, retry_count
- [ ] **ORCH-07**: Single-agent mode works independently as baseline before multi-agent is added
- [ ] **ORCH-08**: Subagent delegation: spawn isolated agents for exploration/research, return summaries to parent without polluting main context

### Context Management

- [ ] **CTX-01**: Smart summary compaction: summarize older conversation turns while keeping recent turns verbatim
- [ ] **CTX-02**: Structured compaction preserves: goal, instructions, discoveries, accomplished work, relevant files
- [ ] **CTX-03**: Compaction triggers at configurable threshold (default ~75% of context window capacity)
- [ ] **CTX-04**: Smart tool output pruning: condense verbose tool outputs (large file reads, long test output) while preserving execution facts
- [ ] **CTX-05**: Context injection: accept external context (specs, schemas, test results, previous outputs) at runtime via API and CLI

### Codebase Intelligence

- [ ] **CTX-06**: Token-budgeted repo map: tree-sitter extracts symbols, PageRank ranks by relevance, budget controls inclusion size

### Persistent Loop

- [ ] **LOOP-01**: Agent runs in a persistent loop and accepts new instructions without restarting
- [ ] **LOOP-02**: CLI client sends instructions to FastAPI server, server runs LangGraph execution
- [ ] **LOOP-03**: Session state persists across instructions via LangGraph checkpointer with thread_id
- [ ] **LOOP-04**: Agent can be interrupted mid-task and resumed with `Command(resume=)`
- [ ] **LOOP-05**: FastAPI server starts graph at lifespan, compiles once, reuses across requests

### Observability

- [ ] **OBS-01**: LangSmith tracing enabled from day one — every tool call, LLM invocation, and agent transition auto-traced
- [ ] **OBS-02**: At least 2 shared trace links: one normal run, one error/recovery path
- [ ] **OBS-03**: Custom metadata tags on traces: task type, agent role, file paths touched, edit success/failure
- [ ] **OBS-04**: Cost tracking per run: token counts (input/output) aggregated per trace for cost analysis deliverable

### Ship Rebuild

- [ ] **SHIP-01**: Agent rebuilds the Ship app from scratch by receiving the Ship spec as injected context
- [ ] **SHIP-02**: Every human intervention during rebuild is documented with: what broke, what was done, what it reveals about agent limitations
- [ ] **SHIP-03**: Progressive difficulty testing: agent proven on small tasks before attempting full Ship rebuild

### Deliverables

- [x] **DLVR-01**: PRESEARCH.md: open source research (2+ agents studied), file editing strategy choice + justification, architecture design
- [ ] **DLVR-02**: CODEAGENT.md: all 8 sections filled progressively (Agent Architecture, File Editing Strategy, Multi-Agent Design, Trace Links, Architecture Decisions, Ship Rebuild Log, Comparative Analysis, Cost Analysis)
- [ ] **DLVR-03**: Comparative Analysis: 7-section report (Executive Summary, Architectural Comparison, Performance Benchmarks, Shortcomings, Advances, Trade-off Analysis, If You Built It Again)
- [ ] **DLVR-04**: AI Development Log: tools/workflow, 3-5 effective prompts, code analysis, strengths/limitations, key learnings
- [ ] **DLVR-05**: AI Cost Analysis: dev spend tracking + production cost projections for 100/1K/10K users
- [x] **DLVR-06**: GitHub repository: setup guide, architecture overview, clone-and-run ready
- [ ] **DLVR-07**: Deployed application: agent + agent-built Ship app publicly accessible on Railway
- [ ] **DLVR-08**: Demo video (3-5 min): surgical edit, multi-agent task, Ship rebuild example
- [ ] **DLVR-09**: Social post: X or LinkedIn with description, features, demo/screenshots, tag @GauntletAI

## v2 Requirements

Deferred to future release. Tracked but not in current roadmap.

### Advanced Features

- **ADV-01**: RAG / embeddings for large codebase context retrieval
- **ADV-02**: Web dashboard for monitoring agent traces and status in real-time
- **ADV-03**: Multi-model provider support (Claude, Gemini, local models)
- **ADV-04**: Autonomous git branching and PR creation
- **ADV-05**: Parallel multi-agent execution (concurrent Coder agents on independent files)
- **ADV-06**: Self-modifying agent that evolves its own tools at runtime

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| AST-based editing | Language-specific, requires parsers per language. Anchor-based covers all file types. |
| Custom tracing system | LangSmith handles this natively with LangGraph — no need to reinvent |
| Real-time streaming UI | CLI-first project. WebSocket complexity not justified for submission |
| Multi-provider support | OpenAI-only constraint. Single provider done well > multi-provider done poorly |
| Self-modifying agent | Research-grade complexity. Debugging nightmare. Fixed tool set is more reliable |
| Parallel multi-agent | Race conditions in file edits. Sequential pipeline is safer and easier to trace |
| User authentication | Single-user agent. No auth needed |
| Mobile interface | Terminal/API only |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| EDIT-01 | Phase 2 | Pending |
| EDIT-02 | Phase 2 | Pending |
| EDIT-03 | Phase 2 | Pending |
| EDIT-04 | Phase 2 | Pending |
| EDIT-05 | Phase 2 | Pending |
| EDIT-06 | Phase 2 | Pending |
| EDIT-07 | Phase 8 | Pending |
| EDIT-08 | Phase 2 | Pending |
| TOOL-01 | Phase 3 | Pending |
| TOOL-02 | Phase 3 | Pending |
| TOOL-03 | Phase 3 | Pending |
| TOOL-04 | Phase 3 | Pending |
| TOOL-05 | Phase 3 | Pending |
| TOOL-06 | Phase 3 | Pending |
| TOOL-07 | Phase 3 | Pending |
| TOOL-08 | Phase 3 | Pending |
| TOOL-09 | Phase 6 | Pending |
| ORCH-01 | Phase 4 | Pending |
| ORCH-02 | Phase 6 | Pending |
| ORCH-03 | Phase 6 | Pending |
| ORCH-04 | Phase 6 | Pending |
| ORCH-05 | Phase 6 | Pending |
| ORCH-06 | Phase 4 | Pending |
| ORCH-07 | Phase 4 | Pending |
| ORCH-08 | Phase 8 | Pending |
| CTX-01 | Phase 5 | Pending |
| CTX-02 | Phase 5 | Pending |
| CTX-03 | Phase 5 | Pending |
| CTX-04 | Phase 5 | Pending |
| CTX-05 | Phase 5 | Pending |
| CTX-06 | Phase 7 | Pending |
| LOOP-01 | Phase 4 | Pending |
| LOOP-02 | Phase 4 | Pending |
| LOOP-03 | Phase 4 | Pending |
| LOOP-04 | Phase 4 | Pending |
| LOOP-05 | Phase 4 | Pending |
| OBS-01 | Phase 4 | Pending |
| OBS-02 | Phase 9 | Pending |
| OBS-03 | Phase 4 | Pending |
| OBS-04 | Phase 4 | Pending |
| SHIP-01 | Phase 9 | Pending |
| SHIP-02 | Phase 9 | Pending |
| SHIP-03 | Phase 8 | Pending |
| DLVR-01 | Phase 1 | Complete |
| DLVR-02 | Phase 10 | Pending |
| DLVR-03 | Phase 10 | Pending |
| DLVR-04 | Phase 10 | Pending |
| DLVR-05 | Phase 10 | Pending |
| DLVR-06 | Phase 1 | Complete |
| DLVR-07 | Phase 10 | Pending |
| DLVR-08 | Phase 10 | Pending |
| DLVR-09 | Phase 10 | Pending |

**Coverage:**
- v1 requirements: 48 total
- Mapped to phases: 48
- Unmapped: 0

---
*Requirements defined: 2026-03-27*
*Last updated: 2026-03-27 after roadmap creation*
