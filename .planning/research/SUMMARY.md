# Project Research Summary

**Project:** Shipyard — Autonomous Coding Agent
**Domain:** Multi-agent coding system (CLI-based, surgical file editing, LangGraph orchestration)
**Researched:** 2026-03-27
**Confidence:** HIGH

## Executive Summary

Shipyard is a multi-agent autonomous coding system in a well-documented, rapidly maturing domain. The established playbook, proven by Aider, SWE-Agent, OpenCode, and Claude Code, converges on a clear set of primitives: anchor-based search/replace editing with a multi-tier fallback chain, tree-sitter codebase mapping, git-backed rollback, and persistent session state. Shipyard's differentiated design — Planner (GPT-5.4) / Coder (GPT-5.3-Codex) / Reviewer (GPT-5.4) pipeline with full LangSmith observability — maps directly to the emerging Planner/Worker/Judge industry pattern and is the strongest position in the open-source space. No open-source coding agent today ships full trace observability; that is Shipyard's clearest competitive claim.

The recommended implementation approach is sequential and dependency-ordered: build the file editing engine first (it is the foundation everything else depends on), layer the tool system on top, wire LangSmith tracing from day one, establish a working single-agent loop, then introduce the multi-agent pipeline only after the single-agent baseline is proven. Context management and codebase mapping come after the core loop is solid, before the Ship app rebuild which stress-tests all of these capabilities together. This order mirrors the dependency graph in FEATURES.md and the pitfall-to-phase mapping in PITFALLS.md.

The primary risk is multi-agent coordination overhead. Research from the MAST study (1,642 traces, 7 frameworks) found coordination breakdowns account for 36.9% of all multi-agent failures, with overall failure rates ranging from 41% to 86.7%. The mitigation is explicit: build single-agent first, benchmark it, add multi-agent only when evidence exists that the single agent fails on specific task types. The secondary risk is the Ship rebuild itself — the agent will work on toy examples but collapse on a real codebase without a working tree-sitter repo map and strong context management. Both risks have clear prevention strategies documented in PITFALLS.md.

## Key Findings

### Recommended Stack

The stack is locked on high-confidence choices with minimal ambiguity. Python 3.12 + LangGraph 1.1.0 + FastAPI 0.135.2 + Pydantic 2.x is the core. LangSmith 0.7.22 provides zero-code auto-tracing via LangGraph. tree-sitter 0.25.2 with tree-sitter-language-pack (not the unmaintained tree-sitter-languages) handles codebase mapping. rapidfuzz handles fuzzy matching in the fallback chain. GitPython manages git operations. For deployment, SQLite checkpointing in development and PostgreSQL on Railway. The OpenAI SDK is accessed exclusively through langchain-openai's ChatOpenAI to preserve LangSmith auto-tracing — direct SDK usage breaks trace instrumentation.

**Core technologies:**
- Python 3.12: Runtime — stable sweet spot for LangGraph, LangSmith, and tree-sitter C extensions
- LangGraph 1.1.0: Agent orchestration — native StateGraph, subgraph support, automatic LangSmith tracing, checkpointing
- GPT-5.4: Planner + Reviewer model — 1M context window, strongest reasoning for planning and code review
- GPT-5.3-Codex: Coder model — purpose-built for agentic coding, trained on search/replace edit formats
- FastAPI 0.135.2: HTTP server — async-native, WebSocket support, lifespan events for persistent agent loop
- LangSmith 0.7.22: Tracing — auto-traces every LangGraph node, tool call, and LLM invocation with zero code
- tree-sitter + tree-sitter-language-pack: Codebase intelligence — Aider-proven AST parsing for repo mapping
- rapidfuzz 3.14.3: Fuzzy matching — C++-backed fallback for the edit matching chain
- GitPython 3.1.46: Git operations — programmatic auto-commit, diff, rollback for edit safety

### Expected Features

The feature research benchmarked Aider, SWE-Agent, Claude Code, OpenCode, and Cursor Agent. The convergence is strong: search/replace editing with fallback matching is the universal standard, every serious agent has git integration and error feedback loops, and context window management is a universal weak point. Shipyard's three-agent pipeline with a Reviewer is genuinely uncommon (most use 2 agents). Full LangSmith observability is unique — no open-source competitor does this.

**Must have (table stakes):**
- Search/replace file editing with 4-tier fallback chain (exact -> whitespace -> indentation -> fuzzy) — every serious agent ships this; missing it makes the agent feel broken
- Edit validation and git-backed rollback — 30% of autonomous runs hit exceptions; without validation, broken code cascades
- Basic tool system (read_file, edit_file, create_file, list_files, search_code, run_command) — the minimum tool set every agent has
- Git auto-commit per edit — trackability and rollback mechanism; Aider's proven pattern
- Error feedback loop (edit -> run -> see error -> fix) — SWE-Agent showed this loop alone achieves 76.8% on SWE-bench
- Context window management (compaction + tool output pruning) — without it, agents degrade or crash on long sessions
- Persistent conversation loop (CLI + FastAPI) — users expect multi-instruction sessions without restarts
- Multi-file editing support — single-file agents are toys; real tasks span multiple files

**Should have (competitive):**
- Multi-agent coordination (Planner / Coder / Reviewer) — three-agent pipeline with Reviewer is rare in open source; maps to emerging Planner/Worker/Judge pattern
- Full LangSmith observability with structured metadata — no open-source competitor does this; clearest differentiation with shareable trace links
- Codebase mapping via tree-sitter + PageRank — required for the Ship rebuild; without this the agent has no whole-repo awareness
- Context injection at runtime — inject specs, schemas, test results mid-session; few agents do this well
- Token-budgeted repo map — fits codebase map within configurable token limit, showing only most relevant symbols
- Cost tracking per run — LangSmith has the data; aggregate for cost analysis deliverable

**Defer (v2+):**
- Subagent delegation — adds coordination complexity, valuable only at scale
- Permission-gated tool access — single-user agent, simple trust model
- Structured compaction categories — basic summarization works first, optimize later
- Web search tool — nice for discovery, not essential for code editing

### Architecture Approach

The architecture follows a 5-layer model: Interface (CLI + FastAPI), Orchestration (LangGraph StateGraph), Tool (8 tools), Safety (syntax validation + git rollback + in-memory snapshots), and Observability (LangSmith auto-tracing). All agents communicate through a single shared `AgentState` TypedDict. The graph flows linearly Planner -> Coder -> Reviewer with conditional edges for Reviewer -> Coder (revision loop) and Reviewer -> Planner (re-plan escape hatch). Each agent node binds a specific model to a role-scoped tool subset via `bind_tools`. Routing is handled by pure state-inspection functions in `graph/routing.py`. The editing engine is isolated in `editing/` as pure functions, fully testable without LLM or LangGraph involvement.

**Major components:**
1. CLI + FastAPI server — thin interface layer; FastAPI holds compiled graph in lifespan, CLI talks to it via httpx
2. LangGraph StateGraph — orchestration backbone; compiled with SQLite (dev) or Postgres (prod) checkpointer; session identity via `thread_id`
3. Planner node (GPT-5.4, read-only tools) — analyzes task, maps codebase, produces structured step-by-step plan as typed list of dicts
4. Coder node (GPT-5.3-Codex, full tools) — executes plan steps via surgical edits using the editing engine
5. Reviewer node (GPT-5.4, read + exec tools) — validates edits against plan, runs tests, approve/revise/reject routing
6. Editing engine (pure Python, `editing/`) — 4-tier fallback chain: exact match -> whitespace-insensitive -> indentation-preserving -> fuzzy
7. Safety layer (`safety/`) — git auto-commits after each successful edit, in-memory snapshots for retry speed, language-specific syntax validation
8. Context manager (`context/`) — summarization compaction at 60% token budget, tree-sitter repo map generation and caching, runtime context injection
9. LangSmith observability — zero-config auto-tracing via LangGraph; structured metadata on every span (file path, match tier, token count, agent)

### Critical Pitfalls

The pitfall research identified 9 failure modes with high empirical backing. The top 5 with prevention strategies:

1. **SEARCH block drift (stale file contents in LLM context)** — Always re-read files immediately before editing in the same agent turn; implement a freshness check in `edit_file` that rejects stale SEARCH blocks with a clear error. This is the single most frequent edit failure mode per Aider's own failure analysis (issue #3895).

2. **Fuzzy match applying edit to the wrong location** — Add line-number hints to SEARCH blocks; require fuzzy match ratio > 0.85 and reject when multiple candidates score similarly; route all fuzzy matches through Reviewer validation before committing. Silent corruption is worse than a failed edit.

3. **Context window saturation degrading edit format compliance** — Implement compaction at 60% token budget; re-inject edit format instructions as a reminder when context exceeds threshold; Aider warns explicitly that above 25K tokens of code context, most models start disobeying their system prompt.

4. **Multi-agent coordination tax exceeding benefits** — Build single-agent first and benchmark it. Use typed schemas (not natural language) for agent handoffs. Keep Reviewer non-blocking for simple single-file edits. MAST study (1,642 traces) found 36.9% of multi-agent failures are coordination breakdowns.

5. **Git rollback losing valid work from earlier edits** — Commit after each individual successful edit (Aider's pattern), not after each task. Maintain the state invariant: in-memory state and git working tree must be identical at the start and end of every agent turn. Test the 3-of-5-edits-succeed rollback scenario explicitly.

## Implications for Roadmap

Based on research, the feature dependency graph and pitfall-to-phase mapping suggest a 5-phase structure. Each phase unlocks the next; none can be safely skipped.

### Phase 1: Foundation — File Editing Engine + Tool System + Tracing
**Rationale:** Everything else depends on the editing engine being correct. PITFALLS.md maps 4 of 9 pitfalls to this phase (SEARCH drift, fuzzy mismatch, tool hallucination, git rollback). LangSmith must be wired from day one — it cannot be retrofitted well and is required for submission from the start. This is also the easiest phase to test in isolation before adding LLM non-determinism.
**Delivers:** Working single-tool edit loop with validation, git safety, and full tracing. The core value proposition demonstrable without multi-agent complexity.
**Addresses (from FEATURES.md P1):** Search/replace editing + fallback chain, edit validation + rollback, basic 6-tool system, git auto-commits, LangSmith tracing, error feedback loop
**Avoids (from PITFALLS.md):** SEARCH block drift, fuzzy match misapplication, tool call hallucination, git rollback data loss

### Phase 2: Single-Agent Loop — Persistent Session + Context Management
**Rationale:** The editing engine in Phase 1 is a library. Phase 2 makes it a usable agent: FastAPI server, CLI client, persistent conversation loop, and context management. Context compaction must exist before long sessions are tested — the Ship rebuild generates 50+ turn sessions and without compaction it will fail. This is also the benchmark baseline that validates whether multi-agent is needed.
**Delivers:** A working CLI coding agent that accepts multiple sequential instructions, maintains session state, manages its own context window, and is benchmarkable on a representative task suite.
**Addresses (from FEATURES.md):** Persistent conversation loop (P1), context window management (P2), context injection (P2), cost tracking (P2)
**Avoids (from PITFALLS.md):** Context window saturation, edit format compliance degradation on long sessions
**Stack elements:** FastAPI + uvicorn, AsyncSqliteSaver checkpointer, LangGraph thread_id sessions, GPT-5.4 Mini for summarization tasks

### Phase 3: Multi-Agent Pipeline — Planner / Coder / Reviewer
**Rationale:** Multi-agent is added only after Phase 2 produces a benchmarked single-agent baseline. Adding it earlier risks the multi-agent coordination tax pitfall and removes the ability to tell whether multi-agent improves outcomes. Phase 3 introduces the Planner -> Coder -> Reviewer StateGraph with typed handoff schemas, revision loops capped at 3 cycles, and Reviewer validation before committing fuzzy matches.
**Delivers:** The full three-agent pipeline. Planner uses GPT-5.4 + read-only tools to produce structured plans. Coder uses GPT-5.3-Codex to execute. Reviewer uses GPT-5.4 to validate and route. Comparative benchmark: multi-agent must outperform single-agent on at least 7 of 10 representative tasks to justify the overhead.
**Addresses (from FEATURES.md):** Multi-agent coordination (P1), full observability with metadata (P2), permission-scoped tool binding (P3)
**Avoids (from PITFALLS.md):** Multi-agent coordination tax (baseline benchmark, structured handoffs, non-blocking Reviewer for simple edits)
**Stack elements:** LangGraph StateGraph conditional edges, role-scoped bind_tools, LangSmith structured metadata on all agent transitions

### Phase 4: Codebase Intelligence — tree-sitter Repo Map + Progressive Testing
**Rationale:** The repo map is the gating requirement for the Ship rebuild. PITFALLS.md explicitly warns that agents "collapse on real codebases" without whole-repo awareness — they reimplemented existing utilities, create files in wrong directories, and break existing imports. Progressive task testing (single-file -> multi-file -> new feature requiring new files -> refactoring) at this phase builds confidence before the full rebuild.
**Delivers:** Token-budgeted tree-sitter repo map integrated into the Planner's context. Incrementally updating map (not regenerated per turn). Validated against progressively harder tasks. Agent can navigate a multi-file codebase, respect existing conventions, and find rather than reinvent existing utilities.
**Addresses (from FEATURES.md):** Codebase mapping / repo awareness (P2), token-budgeted repo map (P2), multi-file editing (P1 — enhanced to whole-repo scale)
**Avoids (from PITFALLS.md):** Ship rebuild trap, codebase awareness failure on real projects
**Stack elements:** tree-sitter 0.25.2, tree-sitter-language-pack, PageRank-based symbol ranking, incremental map caching in `context/codebase_map.py`

### Phase 5: Ship App Rebuild + Comparative Analysis
**Rationale:** The rebuild is the capstone integration test. All prior phases must be solid. This phase produces the comparative analysis deliverable, documents every human intervention (the primary output per the spec), and generates the LangSmith shared trace links required for submission. The agent is pointed at the real Ship app codebase and must reconstruct it with minimal intervention.
**Delivers:** Rebuilt Ship app produced by Shipyard. Human intervention log documenting every failure and recovery. Comparative analysis (7 sections). LangSmith shared trace links (clean execution + error recovery). Cost analysis per run from aggregated LangSmith token data.
**Addresses (from FEATURES.md):** Context injection at runtime (P2 — inject Ship app specs and conventions), cost tracking (P2)
**Avoids (from PITFALLS.md):** Ship rebuild trap (codebase map from Phase 4), context window saturation (compaction from Phase 2), tracing blind spots (structured metadata from Phase 3)

### Phase Ordering Rationale

- Editing engine before agent loop: The fallback chain, git integration, and syntax validation must be correct and unit-tested in isolation before LLM non-determinism is introduced. Testing them through an agent makes every debug session harder.
- Single-agent before multi-agent: MAST study data (41-86.7% multi-agent failure rates) and Cognition/Devin production experience argue strongly against adding multi-agent without a proven single-agent baseline to benchmark against.
- Context management before Ship rebuild: The rebuild generates the longest sessions. Context saturation without Phase 2 compaction would be catastrophic and difficult to isolate as the root cause.
- Codebase map before Ship rebuild: The rebuild pitfall is explicit in the research. Agents collapse on real codebases without whole-repo awareness. The map is not optional for Phase 5 success.
- LangSmith from Phase 1, not Phase 5: Retrofitting tracing at submission time produces shallow traces without structured metadata. Every phase must build trace quality incrementally, not as an afterthought.

### Research Flags

Phases likely needing deeper research during planning:
- **Phase 3 (Multi-agent pipeline):** Agent handoff schema design and Reviewer prompt engineering are nuanced. The "revise" vs "reject" routing boundary needs precise definition to avoid infinite revision loops. Recommend a focused research step on typed handoff schemas and Reviewer prompt patterns before implementation.
- **Phase 4 (Codebase intelligence):** tree-sitter PageRank repo map implementation is complex (symbol extraction per language, graph construction, token budget fitting). Aider's `repomap.py` source is the primary reference. Recommend reviewing it directly during phase planning.

Phases with standard patterns (skip research-phase):
- **Phase 1 (Editing engine + tools):** Aider's edit format and fallback chain are extensively documented with worked examples. LangSmith LangGraph integration is zero-config. Git auto-commit pattern is simple. No research gaps.
- **Phase 2 (Single-agent loop):** FastAPI lifespan + AsyncSqliteSaver + LangGraph thread_id is fully documented with working examples in LangGraph docs. OpenCode's context compaction approach is documented and implementable.
- **Phase 5 (Ship rebuild):** This is execution against a real codebase, not a research problem. Success depends on Phases 1-4 being solid.

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | All versions confirmed on PyPI as of 2026-03-27. LangGraph + LangSmith + FastAPI integration is production-proven. GPT-5.4 and GPT-5.3-Codex model names confirmed against OpenAI developer docs. Single ambiguity: Responses API vs Chat Completions trade-off (see Gaps). |
| Features | HIGH | Based on direct analysis of 5 shipping agents. Convergence across sources is strong. Prioritization is informed by multiple benchmark studies including SWE-bench results and Factory.ai production evaluation. |
| Architecture | HIGH | Shared-state sequential pipeline pattern confirmed by Open SWE, Qodo, and LangGraph's own multi-agent documentation. AgentState schema is concrete and implementation-ready. Project structure is grounded in separation-of-concerns principles backed by multiple source patterns. |
| Pitfalls | HIGH | Multiple independent sources converge on the same failure modes: Aider's empirical failure analysis, MAST study (1,642 traces), Columbia DAPLab 9-failure-pattern study, Cognition/Devin production experience. No major disagreements between sources. |

**Overall confidence:** HIGH

### Gaps to Address

- **Responses API vs Chat Completions:** The Responses API offers 40-80% better caching but langchain-openai does not yet natively support it, which would break LangSmith auto-tracing. Monitor during Phase 2-3; do not build on direct Responses API unless langchain-openai adds support. Default to Chat Completions via ChatOpenAI.
- **GPT-5.3-Codex edit format prompt tuning:** The model is trained on search/replace formats but the exact system prompt framing that elicits clean SEARCH/REPLACE output (vs. prose or code blocks) requires empirical tuning. Budget iteration time in Phase 1 for prompt experimentation.
- **Context compaction quality ceiling:** Factory.ai's evaluation of 36,611 production messages found all known compaction methods score only 2.19-2.45/5.0 on artifact tracking (remembering which files were modified). This is a hard, unsolved problem. Budget Phase 2 time for testing compaction quality, not just implementing it.
- **tree-sitter language grammar quality variation:** tree-sitter-language-pack coverage varies by language. Start with Python/JS/TS for Phase 4 testing and validate coverage before the Ship rebuild. Have a graceful fallback to regex-based parsing for unsupported languages.

## Sources

### Primary (HIGH confidence)
- [LangGraph PyPI + GitHub Releases](https://github.com/langchain-ai/langgraph/releases) — v1.1.0 confirmed, StateGraph, checkpointer API
- [LangSmith PyPI](https://pypi.org/project/langsmith/) — v0.7.22 confirmed, LANGCHAIN_TRACING_V2 auto-tracing
- [FastAPI PyPI](https://pypi.org/project/fastapi/) — v0.135.2 confirmed, lifespan pattern, async WebSocket
- [OpenAI Developer Docs](https://developers.openai.com/api/docs/models/) — GPT-5.4 and GPT-5.3-Codex model names confirmed
- [Aider edit formats documentation](https://aider.chat/docs/more/edit-formats.html) — SEARCH/REPLACE standard, fallback chain design
- [Aider repo map with tree-sitter](https://aider.chat/2023/10/22/repomap.html) — PageRank repo map approach
- [Aider architect/editor pattern](https://aider.chat/2024/09/26/architect.html) — two-model split, 85% benchmark result
- [Aider edit failure analysis (issue #3895)](https://github.com/Aider-AI/aider/issues/3895) — empirical SEARCH block drift analysis
- [SWE-Agent architecture documentation](https://swe-agent.com/latest/background/architecture/) — minimal agent design, tool quality insights
- [OpenCode context management (DeepWiki)](https://deepwiki.com/sst/opencode/2.4-context-management-and-compaction) — structured compaction, 40K token protection
- [9 Critical Failure Patterns of Coding Agents (Columbia DAPLab)](https://daplab.cs.columbia.edu/general/2026/01/08/9-critical-failure-patterns-of-coding-agents.html) — empirical failure mode study
- [The Multi-Agent Trap / MAST study (Towards Data Science)](https://towardsdatascience.com/the-multi-agent-trap/) — 1,642 execution traces, 36.9% coordination breakdown rate
- [Don't Build Multi-Agents (Cognition/Devin)](https://cognition.ai/blog/dont-build-multi-agents) — production multi-agent failure experience
- [LangGraph Persistence Docs](https://docs.langchain.com/oss/python/langgraph/persistence) — checkpointer patterns, thread_id sessions
- [LangGraph Multi-Agent Blog Post](https://blog.langchain.com/langgraph-multi-agent-workflows/) — shared state pattern, ToolNode dispatch

### Secondary (MEDIUM confidence)
- [OpenCode GitHub repository](https://github.com/opencode-ai/opencode) — Plan/Build agent design, permission patterns
- [Claude Code subagents documentation](https://code.claude.com/docs/en/sub-agents) — subagent delegation patterns
- [Debugging Deep Agents with LangSmith](https://blog.langchain.com/debugging-deep-agents-with-langsmith/) — trace metadata best practices
- [Reducing Tool Hallucination via Reliability Alignment](https://arxiv.org/html/2412.04141v1) — tool hallucination rate data
- [Multi-agent workflows often fail (GitHub Blog)](https://github.blog/ai-and-ml/generative-ai/multi-agent-workflows-often-fail-heres-how-to-engineer-ones-that-dont/) — engineering patterns for reliable systems
- [RapidFuzz PyPI](https://pypi.org/project/RapidFuzz/) — v3.14.3, C++ backend, MIT license confirmed

### Tertiary (LOW confidence — validate during implementation)
- [OpenAI Responses API Migration Guide](https://developers.openai.com/api/docs/guides/migrate-to-responses) — 40-80% caching benefit claim; langchain-openai support not yet confirmed
- [Factory.ai compaction quality evaluation](https://factory.ai) — 2.19-2.45/5.0 artifact tracking score; methodology details not fully available

---
*Research completed: 2026-03-27*
*Ready for roadmap: yes*
