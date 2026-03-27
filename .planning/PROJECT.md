# Shipyard

## What This Is

An autonomous coding agent that runs in a persistent loop, accepts natural language instructions, and makes surgical edits to any codebase. It coordinates multiple specialized AI agents (Planner, Coder, Reviewer) via LangGraph, uses anchor-based file editing with fallback matching, and traces every action through LangSmith. The agent is then used to rebuild the Ship app from scratch as its integration test, producing a comparative analysis of the result.

## Core Value

The agent must reliably make targeted, surgical file edits without breaking surrounding code — everything else (multi-agent, tracing, deployment) builds on this foundation.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Persistent agent loop that accepts new instructions without restarting (CLI + FastAPI)
- [ ] Anchor-based surgical file editing with Aider-style fallback chain (exact → whitespace-insensitive → indentation-preserving → fuzzy)
- [ ] Edit validation: syntax checking after every edit, rollback on failure (git-based + in-memory snapshots)
- [ ] Multi-agent coordination: Planner (GPT-5.4) plans approach, Coder (GPT-5.3-Codex) writes/edits code, Reviewer (GPT-5.4) validates output
- [ ] LangGraph state machine orchestrating agent transitions with typed state schema
- [ ] Context injection: accept external context (specs, schemas, test results, previous outputs) at runtime
- [ ] Smart context management: summarize older turns, keep recent verbatim, prune old tool outputs
- [ ] Codebase mapping: tree-sitter-based repo map (Aider-inspired) for whole-repo awareness
- [ ] Tool system: read_file, edit_file, create_file, list_files, search_code, run_command, web_search, codebase_map
- [ ] LangSmith tracing wired from day one — every tool call, LLM invocation, and agent transition traced
- [ ] At least 2 shared trace links showing different execution paths (normal run + error/recovery path)
- [ ] Ship app rebuild: direct the agent at the Ship app and document every intervention
- [ ] Comparative analysis: 7-section written analysis comparing agent-built Ship vs original
- [ ] PRESEARCH.md: open source research (Aider, SWE-Agent, OpenCode) + architecture decisions
- [ ] CODEAGENT.md: all sections filled progressively (architecture, file editing, multi-agent, traces, decisions, rebuild log, comparative analysis, cost analysis)
- [ ] AI Development Log: tools, prompts, code analysis, learnings
- [ ] AI Cost Analysis: dev spend + projections for 100/1K/10K users
- [ ] Deployment: agent + agent-built Ship app publicly accessible (Railway)
- [ ] Demo video (3-5 min): surgical edit, multi-agent task, Ship rebuild example
- [ ] GitHub repo: setup guide, architecture overview, clone-and-run ready
- [ ] Social post: X or LinkedIn with description, features, demo/screenshots

### Out of Scope

- Web UI for agent interaction — CLI-first, web dashboard only if time permits
- OAuth/user authentication — single-user agent, no auth needed
- Real-time collaboration — one user, one agent instance
- Mobile interface — terminal/API only
- Supporting non-OpenAI models — OpenAI SDK only (GPT-5.4 + GPT-5.3-Codex)
- AST-based editing — too language-specific, anchor-based covers all file types
- Custom tracing system — LangSmith handles this natively with LangGraph

## Context

### Technical Environment
- **LLMs:** GPT-5.4 (planning/reasoning, 1M context) + GPT-5.3-Codex (code generation/editing, agentic coding)
- **Orchestration:** LangGraph (state machine, multi-agent coordination)
- **Backend:** Python + FastAPI
- **Tracing:** LangSmith (auto-traces LangGraph)
- **Deployment:** Railway
- **Language:** Python throughout

### Open Source Research (feeds PRESEARCH.md)
- **Aider:** Search/replace edit format with fallback matching chain. Repo map via tree-sitter + PageRank. Architect/Editor two-model pattern. Git-first auto-commits.
- **SWE-Agent:** Edit→test→fix loop. Absolute file paths eliminate errors. Tool design > prompt engineering. 100-line agent scores 76.8% on SWE-bench.
- **OpenCode:** Token-aware context compaction with smart summaries. Event-driven multi-agent messaging. Client/server architecture.

### Architecture Decisions Locked
- **File editing:** Anchor-based (search/replace) with Aider-style fallback chain
- **Multi-agent:** Planner (GPT-5.4) → Coder (GPT-5.3-Codex) → Reviewer (GPT-5.4)
- **State:** LangGraph TypedDict with messages, task, plan, files_in_context, codebase_map, injected_context, file_snapshots, edits_made, summary, error state
- **Persistent loop:** CLI client → FastAPI server → LangGraph execution
- **Error recovery:** Git-based rollback + in-memory file snapshots
- **Context:** Smart summary compaction (summarize old turns, keep recent verbatim)

### Ship App
- Provided by the course (Gauntlet AI)
- Agent rebuilds it from scratch as integration test
- Every human intervention during rebuild is documented as analysis data
- The rebuild generates data for the 7-section comparative analysis

## Constraints

- **Tech stack**: Python + FastAPI + LangGraph + OpenAI SDK + LangSmith — locked
- **LLM provider**: OpenAI only (GPT-5.4 + GPT-5.3-Codex) — unlimited tokens available
- **Deployment**: Must be publicly accessible for final submission (Railway)
- **Deliverables**: All items in submission requirements table must be complete
- **Tracing**: Every agent run must be traceable via LangSmith — at least 2 shared trace links required
- **File editing**: Must be genuinely surgical — no full-file rewrites. This is the most scrutinized requirement.
- **No mocking**: Run against real code at all stages — no mocked responses

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Anchor-based file editing over unified diff | LLMs struggle with diff format; anchors are robust, language-agnostic, and proven (Aider uses search/replace) | — Pending |
| Tiered model approach (GPT-5.4 + GPT-5.3-Codex) | GPT-5.4 for reasoning/planning (1M context), GPT-5.3-Codex for code gen (purpose-built for agentic coding) | — Pending |
| LangGraph over custom loop | Native multi-agent, state machines, LangSmith auto-tracing. Spec recommends it. | — Pending |
| CLI + FastAPI over pure CLI | Clean separation of interface and execution. Deploy-ready from day one. | — Pending |
| Git rollback + in-memory snapshots | Git for persistence across crashes, in-memory for speed during edit→retry cycles | — Pending |
| Smart summary over RAG for context | Simpler to implement, proven by OpenCode. RAG adds embedding infra complexity for marginal benefit on single-session tasks. | — Pending |
| Generic agent pointed at Ship (not Ship-specific) | Spec evaluates the agent, not the clone. Generic agent + context injection = better architecture. | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd:transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd:complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-03-27 after initialization*
