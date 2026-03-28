# Roadmap: Shipyard

## Overview

Shipyard is built bottom-up from its core value: reliable surgical file editing. The editing engine comes first, tested in isolation before LLM non-determinism enters. Tools layer on top, then a single-agent loop proves the baseline works. Only after benchmarking single-agent do we add multi-agent coordination. Codebase intelligence and context management make the agent capable on real codebases. The Ship rebuild is the capstone integration test, and all written deliverables, deployment, and polish close it out.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [ ] **Phase 1: Project Foundation + Pre-Research** - Scaffold project structure, install dependencies, write PRESEARCH.md deliverable
- [ ] **Phase 2: File Editing Engine** - Build the anchor-based search/replace engine with 4-tier fallback, syntax validation, and git/in-memory rollback
- [ ] **Phase 3: Core Tool System** - Implement the 8 tools that agents use to interact with codebases
- [ ] **Phase 4: Single-Agent Loop + Tracing** - Wire LangGraph state machine, FastAPI server, CLI client, persistent sessions, and LangSmith tracing
- [ ] **Phase 5: Context Management** - Smart compaction, tool output pruning, context injection, and token-budgeted awareness
- [ ] **Phase 6: Multi-Agent Pipeline** - Planner/Coder/Reviewer graph with conditional routing, typed handoffs, and permission-gated tools
- [ ] **Phase 7: Codebase Intelligence** - tree-sitter repo map with PageRank ranking and token budget fitting
- [ ] **Phase 8: Integration Hardening** - Multi-file edit coordination, progressive difficulty testing, subagent delegation, end-to-end stress testing
- [ ] **Phase 9: Ship App Rebuild** - Direct agent at Ship app, document every intervention, generate trace links
- [ ] **Phase 10: Deliverables + Deployment** - All written deliverables, Railway deployment, demo video, social post

## Phase Details

### Phase 1: Project Foundation + Pre-Research
**Goal**: Project is runnable, dependencies resolve, and the PRESEARCH.md deliverable captures the open-source research and architecture decisions that inform every subsequent phase
**Depends on**: Nothing (first phase)
**Requirements**: DLVR-01, DLVR-06
**Success Criteria** (what must be TRUE):
  1. Running `pip install -e .` (or equivalent) succeeds and all core dependencies (LangGraph, FastAPI, LangSmith, tree-sitter, rapidfuzz, GitPython) are importable
  2. Project directory structure matches the 5-layer architecture (interface, orchestration, tools, safety, observability) with placeholder modules
  3. PRESEARCH.md exists with research on 2+ open-source agents, file editing strategy justification, and architecture design narrative
  4. GitHub repository is initialized with README containing setup guide and architecture overview
**Plans**: 3 plans
Plans:
- [x] 01-01-PLAN.md — Scaffold project structure, install dependencies, verify imports
- [x] 01-02-PLAN.md — Write PRESEARCH.md deliverable (13-question checklist)
- [x] 01-03-PLAN.md — Write README.md, initialize GitHub repository

### Phase 2: File Editing Engine
**Goal**: The agent can make targeted, surgical edits to any file without breaking surrounding code -- the core value proposition, tested and proven in isolation before any LLM is involved
**Depends on**: Phase 1
**Requirements**: EDIT-01, EDIT-02, EDIT-03, EDIT-04, EDIT-05, EDIT-06, EDIT-08
**Success Criteria** (what must be TRUE):
  1. Given a search/replace block, the engine locates the exact match in a file and replaces only that block, leaving all other lines untouched
  2. When exact match fails, the engine falls through whitespace-insensitive, indentation-preserving, and fuzzy tiers in order, and the correct tier succeeds
  3. After every edit, syntax validation runs (Python ast.parse, JS esprima, generic bracket matching) and rejects edits that produce invalid syntax
  4. Failed edits are rolled back via git snapshot (auto-commit before edit, revert on failure) and in-memory snapshot (fast retry without git overhead)
  5. When a SEARCH block matches multiple locations, the engine rejects the edit and reports the ambiguity rather than guessing
**Plans**: TBD

### Phase 3: Core Tool System
**Goal**: Agents have a complete set of tools to read, write, search, navigate, and execute commands against any codebase
**Depends on**: Phase 2
**Requirements**: TOOL-01, TOOL-02, TOOL-03, TOOL-04, TOOL-05, TOOL-06, TOOL-07, TOOL-08
**Success Criteria** (what must be TRUE):
  1. `read_file` returns file contents (full or line range) using absolute paths; `create_file` creates new files and refuses to overwrite existing ones
  2. `edit_file` applies the Phase 2 editing engine with full fallback chain and returns success/failure with match tier used
  3. `list_files` supports glob patterns and `search_code` supports regex with file-type filtering across a codebase
  4. `run_command` executes shell commands with configurable timeout, captures stdout/stderr, and handles errors gracefully
  5. `web_search` retrieves external documentation/resources; `codebase_map` generates a tree-sitter-based repo map of symbols and structure
**Plans**: TBD

### Phase 4: Single-Agent Loop + Tracing
**Goal**: A working CLI coding agent that accepts instructions, executes them using tools, persists session state across interactions, and traces every action through LangSmith
**Depends on**: Phase 3
**Requirements**: ORCH-01, ORCH-06, ORCH-07, LOOP-01, LOOP-02, LOOP-03, LOOP-04, LOOP-05, OBS-01, OBS-03, OBS-04
**Success Criteria** (what must be TRUE):
  1. User types an instruction in the CLI, the agent reads relevant code, makes edits, and reports what it did -- without restarting between instructions
  2. Session state persists across multiple instructions via LangGraph checkpointer with thread_id (conversation history, working directory, files in context all preserved)
  3. Agent can be interrupted mid-task and resumed; FastAPI server compiles graph once at lifespan and reuses across requests
  4. Every tool call, LLM invocation, and agent transition appears in LangSmith with custom metadata tags (task type, agent role, file paths touched, edit success/failure)
  5. Token counts (input/output) are aggregated per trace for cost tracking
**Plans**: TBD

### Phase 5: Context Management
**Goal**: The agent manages its own context window intelligently -- compacting old turns, pruning verbose tool outputs, accepting external context, and never degrading due to context saturation
**Depends on**: Phase 4
**Requirements**: CTX-01, CTX-02, CTX-03, CTX-04, CTX-05
**Success Criteria** (what must be TRUE):
  1. On long sessions (20+ turns), older conversation turns are automatically summarized while recent turns remain verbatim, preserving goal/instructions/discoveries/accomplished work/relevant files
  2. Compaction triggers at a configurable threshold (~75% of context window capacity) and the agent continues working normally after compaction
  3. Verbose tool outputs (large file reads, long test output) are automatically condensed while preserving key execution facts
  4. External context (specs, schemas, test results) can be injected at runtime via both CLI flag and API endpoint, and the agent incorporates it into its reasoning
**Plans**: TBD

### Phase 6: Multi-Agent Pipeline
**Goal**: The Planner/Coder/Reviewer pipeline coordinates via LangGraph, with each agent using the right model and tools for its role, and the Reviewer catching errors before they ship
**Depends on**: Phase 4, Phase 5
**Requirements**: ORCH-02, ORCH-03, ORCH-04, ORCH-05, TOOL-09
**Success Criteria** (what must be TRUE):
  1. Planner (GPT-5.4) analyzes a task using read-only tools and produces a structured step-by-step plan before any code is written
  2. Coder (GPT-5.3-Codex) executes plan steps using full tool access, making surgical edits per the plan
  3. Reviewer (GPT-5.4) validates Coder output against the plan, checks for correctness, and either approves or sends back for revision with specific feedback
  4. When Reviewer rejects, flow returns to Coder with feedback (max 3 retries before escalating to user); the revision loop is visible in LangSmith traces
  5. Tools are permission-gated: Planner gets read-only, Coder gets full access, Reviewer gets read + execute
**Plans**: TBD

### Phase 7: Codebase Intelligence
**Goal**: The agent understands whole-repo structure through a tree-sitter-powered repo map, enabling it to navigate real codebases without reimplementing existing code or misplacing files
**Depends on**: Phase 3, Phase 5
**Requirements**: CTX-06
**Success Criteria** (what must be TRUE):
  1. The repo map shows key symbols, classes, and functions across the codebase, ranked by relevance using PageRank
  2. The repo map fits within a configurable token budget, including only the most relevant symbols when the budget is tight
  3. The Planner agent uses the repo map to find existing utilities and conventions before proposing new code
**Plans**: TBD

### Phase 8: Integration Hardening
**Goal**: The full agent pipeline is proven on progressively harder tasks -- single-file edits, multi-file coordination, new feature creation, and refactoring -- with subagent delegation for complex exploration
**Depends on**: Phase 6, Phase 7
**Requirements**: EDIT-07, ORCH-08, SHIP-03
**Success Criteria** (what must be TRUE):
  1. Agent successfully coordinates edits across multiple files within a single task, tracking dependencies between changes (e.g., renaming a function updates all call sites)
  2. Agent handles progressively harder tasks: single-file edit, multi-file edit, new feature requiring new files, refactoring across existing files
  3. Subagent delegation works: isolated agents can explore/research and return summaries to the parent without polluting the main conversation context
  4. On task failure, the agent recovers gracefully (rollback, re-plan, retry) rather than cascading into broken state
**Plans**: TBD

### Phase 9: Ship App Rebuild
**Goal**: The agent rebuilds the Ship app from scratch using injected specs as context, with every human intervention documented, producing the trace links and intervention log needed for the comparative analysis
**Depends on**: Phase 8
**Requirements**: SHIP-01, SHIP-02, OBS-02
**Success Criteria** (what must be TRUE):
  1. Agent receives the Ship app spec as injected context and produces a working rebuild with minimal human intervention
  2. Every human intervention is documented with: what broke, what was done manually, and what it reveals about agent limitations
  3. At least 2 shared LangSmith trace links exist: one showing a clean execution path, one showing an error/recovery path
  4. The rebuild produces enough data (intervention log, traces, code output) to support the 7-section comparative analysis
**Plans**: TBD

### Phase 10: Deliverables + Deployment
**Goal**: All submission deliverables are complete, the agent and agent-built Ship app are deployed and publicly accessible, and the project is presentation-ready
**Depends on**: Phase 9
**Requirements**: DLVR-02, DLVR-03, DLVR-04, DLVR-05, DLVR-07, DLVR-08, DLVR-09
**Success Criteria** (what must be TRUE):
  1. CODEAGENT.md has all 8 sections filled (Architecture, File Editing, Multi-Agent, Traces, Decisions, Rebuild Log, Comparative Analysis, Cost Analysis)
  2. Comparative Analysis covers all 7 sections (Executive Summary, Architectural Comparison, Performance Benchmarks, Shortcomings, Advances, Trade-off Analysis, If You Built It Again)
  3. AI Development Log documents tools/workflow, 3-5 effective prompts, code analysis, strengths/limitations, and key learnings
  4. Agent and agent-built Ship app are deployed on Railway and publicly accessible via URL
  5. Demo video (3-5 min) shows a surgical edit, a multi-agent task, and a Ship rebuild example; social post is published with description, features, and demo link

## Progress

**Execution Order:**
Phases execute in numeric order: 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 7 -> 8 -> 9 -> 10

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Project Foundation + Pre-Research | 0/3 | Planning | - |
| 2. File Editing Engine | 0/? | Not started | - |
| 3. Core Tool System | 0/? | Not started | - |
| 4. Single-Agent Loop + Tracing | 0/? | Not started | - |
| 5. Context Management | 0/? | Not started | - |
| 6. Multi-Agent Pipeline | 0/? | Not started | - |
| 7. Codebase Intelligence | 0/? | Not started | - |
| 8. Integration Hardening | 0/? | Not started | - |
| 9. Ship App Rebuild | 0/? | Not started | - |
| 10. Deliverables + Deployment | 0/? | Not started | - |
