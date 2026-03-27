# Feature Research: Autonomous Coding Agents

**Domain:** Autonomous coding agents (CLI-based, multi-agent, surgical file editing)
**Researched:** 2026-03-27
**Confidence:** HIGH (based on analysis of Aider, SWE-Agent, Claude Code, OpenCode, Cursor Agent)

## Feature Landscape

### Table Stakes (Users Expect These)

Features every serious coding agent ships. Missing any of these makes the agent feel broken.

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **Search/replace file editing** | Every agent uses anchor-based edits, not full-file rewrites. Users expect surgical precision. | MEDIUM | Aider's SEARCH/REPLACE blocks are the proven standard. LLMs fail at unified diff format -- search/replace is more reliable. |
| **Fallback matching chain** | Exact match fails 20-30% of the time due to whitespace, indentation drift. Without fallback, agent stalls. | MEDIUM | Chain: exact match -> whitespace-insensitive -> indentation-preserving -> fuzzy (Levenshtein). Aider, RooCode, and Codex all converge on this pattern. |
| **Edit validation and rollback** | 30% of autonomous runs hit exceptions. Without validation, broken code cascades. | MEDIUM | Syntax check after every edit. Git-based rollback for persistence, in-memory snapshots for speed during retry loops. Claude Code uses checkpoints; Aider uses git auto-commits. |
| **Codebase mapping / repo awareness** | Agent cannot make correct cross-file edits without understanding repo structure. | HIGH | Aider's tree-sitter + PageRank approach is SOTA. Extracts symbol definitions/references, ranks by relevance, fits within token budget via --map-tokens. |
| **File read/write/create tools** | Basic filesystem operations are the minimum tool set. | LOW | Every agent has these. read_file, write_file/edit_file, create_file, list_files. |
| **Code search (grep/ripgrep)** | Agent must find relevant code without reading every file. | LOW | search_code / grep tool. SWE-Agent showed that good search tools matter more than prompt engineering. |
| **Command execution (shell/bash)** | Agent must run tests, linters, build commands. | LOW | run_command / bash tool with timeout, output capture, and error handling. Security: sandbox or permission-gated. |
| **Git integration** | Every edit should be trackable. Users expect undo capability. | MEDIUM | Auto-commit each edit (Aider pattern). Branch management. Rollback via git reset. Descriptive commit messages. |
| **Context window management** | Long sessions overflow context. Without compaction, agent degrades or crashes. | HIGH | Summarize old turns, keep recent verbatim, prune old tool outputs. OpenCode triggers at ~75% capacity with 20K token safety buffer. Claude Code triggers at 75-92%. |
| **Error feedback loop** | Agent must see error output and self-correct. | MEDIUM | Edit -> test -> see error -> fix cycle. SWE-Agent showed this loop alone (100 lines of agent code) achieves 76.8% on SWE-bench. |
| **Persistent conversation loop** | Users expect to issue multiple instructions without restarting. | MEDIUM | CLI session that maintains state across instructions. Every agent supports this. |
| **Multi-file editing** | Real tasks span multiple files. Single-file agents are toys. | MEDIUM | Agent must track which files are in context, coordinate edits across them, and handle dependencies between changes. |

### Differentiators (Competitive Advantage)

Features that separate good agents from great ones. Not required to function, but create real value.

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **Architect/Editor two-model split** | Separating reasoning from editing produces SOTA results (85% on Aider's benchmark). Architect focuses on the problem; Editor focuses on formatting edits correctly. | MEDIUM | Aider pioneered this. Maps directly to Shipyard's Planner (GPT-5.4) / Coder (GPT-5.3-Codex) design. This is the strongest differentiator when done well. |
| **Multi-agent coordination (Planner/Coder/Reviewer)** | Three-agent pattern catches errors before they compound. Reviewer validates output quality, reducing rework. | HIGH | Emerging industry pattern: Planner -> Coder -> Reviewer. OpenCode has Plan/Build agents. Claude Code uses subagents. Adding a Reviewer agent is less common and genuinely differentiating. |
| **Full observability / tracing** | Most agents are black boxes. Traceable agents build trust and enable debugging. | MEDIUM | LangSmith + LangGraph gives this nearly for free: every tool call, LLM invocation, agent transition traced automatically. Shared trace links are powerful for demos and debugging. |
| **Context injection at runtime** | Agent can receive external specs, schemas, test results mid-session. Makes agent generic rather than hardcoded. | MEDIUM | Few agents do this well. Most rely on user pasting context into chat. Structured injection (files, schemas, test output) at API level is differentiating. |
| **Smart tool output pruning** | Separate from conversation compaction: prune verbose tool outputs (e.g., large file reads, long test output) while preserving execution facts. | MEDIUM | OpenCode protects last 40K tokens of tool output, prunes older outputs to "[tool executed: read_file, result: 200 lines]". Prevents tool output from dominating context. |
| **Subagent delegation** | Spawn isolated agents for exploration/research tasks, return only summaries to parent. Prevents context pollution. | HIGH | Claude Code and Cursor both use subagents for parallel work. OpenCode has Explore subagent (read-only). Keeps main context clean. |
| **Token-budgeted repo map** | Repo map that fits within a configurable token budget, showing only the most relevant symbols. | MEDIUM | Aider's approach: tree-sitter extracts all symbols, PageRank ranks them, budget controls how much map to include. Better than sending entire file trees. |
| **Structured compaction with categories** | Compaction that preserves goal, instructions, discoveries, accomplished work, and relevant files as structured data rather than a prose blob. | MEDIUM | OpenCode's approach is best-in-class: compaction produces structured sections (Goal, Instructions, Discoveries, Accomplished, Relevant Files). |
| **Permission-gated tool access** | Different agents/modes have different tool permissions (read-only for planning, full access for coding). | LOW | OpenCode does this: Plan agent has edit/bash set to "ask", Build agent has full access. Reduces accidental damage during analysis phases. |
| **Cost tracking per run** | Understanding token costs per operation. Valuable for the cost analysis deliverable. | LOW | LangSmith provides token counts per trace. Aggregate per run for cost analysis. |

### Anti-Features (Deliberately NOT Building)

Features that seem appealing but create problems for this project's scope and goals.

| Feature | Why Requested | Why Problematic | Alternative |
|---------|---------------|-----------------|-------------|
| **AST-based editing** | "More precise than text-based editing" | Language-specific: need parsers for every language. Brittle with malformed code. Anchor-based editing is language-agnostic and proven. Project scope explicitly excludes this. | Anchor-based search/replace with fallback chain handles all file types. |
| **RAG / embeddings for context** | "Better retrieval for large codebases" | Adds embedding infrastructure, vector DB, chunking strategy. Marginal benefit over tree-sitter repo map + search for single-session tasks. | Tree-sitter repo map + code search tool. Smart summarization for context management. |
| **Real-time streaming UI / Web dashboard** | "Users want to see agent think in real-time" | CLI-first project. Streaming adds WebSocket complexity, frontend state management. Out of scope per PROJECT.md. | CLI output with clear step-by-step progress. FastAPI endpoint returns complete results. |
| **Multi-model provider support** | "Support Claude, Gemini, local models" | Scope creep. Each provider has different edit format strengths, token limits, API quirks. Project is OpenAI-only by constraint. | Single-provider (OpenAI) done well. GPT-5.4 for reasoning, GPT-5.3-Codex for code gen. |
| **Autonomous git branching / PR creation** | "Agent should manage its own branches and PRs" | Over-automation for a portfolio project. Git auto-commits are useful; branch management adds complexity without demonstrating core value. | Auto-commit each edit with descriptive messages. Manual branch management. |
| **Self-modifying agent (Live-SWE-Agent pattern)** | "Agent that improves itself at runtime" | Research-grade complexity. Unstable in production. Debugging a self-modifying agent is a nightmare. | Fixed tool set with well-defined interfaces. Agent improves through better prompts, not self-modification. |
| **Parallel multi-agent execution** | "Run Planner and Coder simultaneously" | LangGraph supports this, but parallel agents create merge conflicts in file edits and race conditions in state. Sequential is safer and easier to trace. | Sequential pipeline: Planner -> Coder -> Reviewer. Subagents can parallelize read-only exploration only. |
| **Custom tracing system** | "Build our own trace viewer" | LangSmith handles this natively with LangGraph. Building custom tracing is reinventing the wheel. | LangSmith auto-traces. Use @traceable for edge cases only. |

## Feature Dependencies

```
[Fallback Matching Chain]
    requires [Search/Replace File Editing]

[Edit Validation & Rollback]
    requires [Search/Replace File Editing]
    requires [Git Integration]

[Codebase Mapping (tree-sitter)]
    requires [File Read Tools]
    enhances [Multi-File Editing]
    enhances [Context Injection]

[Architect/Editor Split (Planner/Coder)]
    requires [Search/Replace File Editing]
    requires [LangGraph State Machine]

[Reviewer Agent]
    requires [Architect/Editor Split]
    requires [Edit Validation]

[Context Window Management]
    requires [Persistent Conversation Loop]
    enhances [Multi-File Editing]

[Smart Tool Output Pruning]
    enhances [Context Window Management]

[Subagent Delegation]
    requires [Multi-Agent Coordination]
    enhances [Context Window Management]

[Token-Budgeted Repo Map]
    requires [Codebase Mapping]

[Full Observability / Tracing]
    requires [LangSmith Integration]
    enhances [Multi-Agent Coordination]
    enhances [Error Feedback Loop]

[Context Injection]
    requires [Persistent Conversation Loop]
    enhances [Multi-Agent Coordination]

[Permission-Gated Tools]
    requires [Multi-Agent Coordination]
```

### Dependency Notes

- **Fallback Matching Chain requires Search/Replace Editing:** The chain is meaningless without the base edit format to fall back from. Build them together.
- **Edit Validation requires Git Integration:** Git provides the rollback mechanism when validation fails. Wire git auto-commits before building validation.
- **Architect/Editor Split IS the multi-agent pattern:** Shipyard's Planner (GPT-5.4) reasons about the problem; Coder (GPT-5.3-Codex) formats edits. This maps 1:1 to Aider's Architect/Editor, which produces SOTA results.
- **Reviewer requires both coordination and validation:** The Reviewer agent needs the edit validation infrastructure to check edits, and the multi-agent pipeline to sit in.
- **Subagent Delegation enhances Context Window Management:** Subagents isolate exploration in clean context, returning only summaries -- a powerful compaction strategy.
- **Tracing enhances everything:** LangSmith traces are the debugging story for every other feature. Wire it first, not last.

## MVP Definition

### Launch With (v1)

Minimum viable agent -- what's needed to demonstrate surgical editing works.

- [ ] **Basic tool system** (read_file, edit_file, create_file, list_files, search_code, run_command) -- foundation everything builds on
- [ ] **Search/replace file editing with fallback chain** -- the core value proposition, most scrutinized requirement
- [ ] **Edit validation (syntax check + git rollback)** -- safety net, without this edits break code silently
- [ ] **Git integration with auto-commits** -- trackability and rollback mechanism
- [ ] **LangGraph state machine** -- orchestration backbone for all agent coordination
- [ ] **LangSmith tracing** -- wire from day one. Zero-cost with LangGraph, impossible to retrofit well
- [ ] **Persistent conversation loop** (CLI + FastAPI) -- usable agent that accepts multiple instructions
- [ ] **Error feedback loop** (edit -> run -> see error -> fix) -- basic self-correction

### Add After Validation (v1.x)

Features to add once the core editing loop is solid.

- [ ] **Multi-agent coordination (Planner/Coder/Reviewer)** -- add when single-agent editing works reliably
- [ ] **Codebase mapping (tree-sitter repo map)** -- add when agent needs whole-repo awareness for Ship rebuild
- [ ] **Context window management (compaction + pruning)** -- add when sessions get long enough to overflow
- [ ] **Context injection** -- add when running the Ship app rebuild (need to inject specs)
- [ ] **Token-budgeted repo map** -- add when repos are large enough that full map overflows context
- [ ] **Cost tracking** -- add when preparing cost analysis deliverable. LangSmith has the data; just aggregate it.

### Future Consideration (v2+)

Features to defer until core is production-quality.

- [ ] **Subagent delegation** -- defer: adds coordination complexity, only valuable at scale
- [ ] **Permission-gated tool access** -- defer: single-user agent, trust model is simple
- [ ] **Structured compaction categories** -- defer: basic summarization works first, optimize later
- [ ] **Web search tool** -- defer: nice for discovery, not essential for code editing

## Feature Prioritization Matrix

| Feature | User Value | Implementation Cost | Priority |
|---------|------------|---------------------|----------|
| Search/replace editing + fallback chain | HIGH | MEDIUM | P1 |
| Edit validation + rollback | HIGH | MEDIUM | P1 |
| Basic tool system (6 tools) | HIGH | LOW | P1 |
| Git auto-commits | HIGH | LOW | P1 |
| LangGraph state machine | HIGH | MEDIUM | P1 |
| LangSmith tracing | HIGH | LOW | P1 |
| Persistent loop (CLI + FastAPI) | HIGH | MEDIUM | P1 |
| Error feedback loop | HIGH | LOW | P1 |
| Multi-agent (Planner/Coder/Reviewer) | HIGH | HIGH | P1 |
| Codebase mapping (tree-sitter) | MEDIUM | HIGH | P2 |
| Context compaction + tool pruning | MEDIUM | MEDIUM | P2 |
| Context injection | MEDIUM | LOW | P2 |
| Token-budgeted repo map | MEDIUM | MEDIUM | P2 |
| Cost tracking per run | MEDIUM | LOW | P2 |
| Subagent delegation | LOW | HIGH | P3 |
| Permission-gated tools | LOW | LOW | P3 |
| Structured compaction categories | LOW | MEDIUM | P3 |

**Priority key:**
- P1: Must have for launch -- required by project spec or core value
- P2: Should have, add during Ship rebuild phase
- P3: Nice to have, only if time permits

## Competitor Feature Analysis

| Feature | Aider | SWE-Agent | Claude Code | OpenCode | Cursor Agent | Shipyard Approach |
|---------|-------|-----------|-------------|----------|--------------|-------------------|
| **Edit format** | Search/replace (6 variants) | Diff-based editor | Proprietary (unknown internals) | Search/replace | Sketch + Apply model | Search/replace with Aider-style fallback chain |
| **Fallback matching** | Exact -> whitespace -> fuzzy | Basic fallback | Unknown (likely robust) | Similar to Aider | Apply model handles fuzzy | Exact -> whitespace-insensitive -> indent-preserving -> fuzzy |
| **Multi-agent** | Architect/Editor (2 models) | Single agent | Subagents (parallel) | Plan/Build (2 agents) | Subagents (parallel) | Planner/Coder/Reviewer (3 agents, sequential) |
| **Codebase map** | tree-sitter + PageRank | File navigation tools | Agentic search (auto) | File tree | @Codebase indexing | tree-sitter repo map (Aider-inspired) |
| **Context mgmt** | Token-limited repo map | Fixed context window | Auto-compaction (75-92%) | Auto-compact with structured summary | @context + Notepads | Smart summary compaction (OpenCode-inspired) |
| **Git integration** | Auto-commit every edit | Docker sandbox | Checkpoint system | Git-backed sessions | Checkpoint system | Auto-commit + in-memory snapshots |
| **Tracing** | None | None | Internal (not exposed) | None | None | LangSmith (full public trace visibility) |
| **Error recovery** | Lint -> auto-fix | Edit -> test -> fix loop | Checkpoint rewind | Error retry | Checkpoint rewind | Syntax check -> rollback -> retry with error context |
| **Unique strength** | Edit format maturity | Minimal agent design | Scale + polish | Privacy + compaction | IDE integration | Tracing + three-agent review |

### Key Competitive Insights

1. **No open-source agent does tracing well.** Aider, SWE-Agent, OpenCode have zero observability into agent decisions. This is Shipyard's clearest differentiator -- full LangSmith traces of every tool call, LLM invocation, and agent transition, with shareable trace links.

2. **Three-agent review is uncommon.** Most agents use 1-2 agents (Architect/Editor or Plan/Build). Adding a Reviewer that validates Coder output before accepting edits is genuinely novel in the open-source space. The Planner/Coder/Reviewer pipeline maps to the industry-emerging pattern of Planner/Worker/Judge.

3. **Aider's edit format is the proven standard.** Search/replace with fallback matching is battle-tested across millions of edits. Do not invent a new format -- adopt and implement Aider's pattern.

4. **Context management is universally weak.** Factory.ai's evaluation of 36,611 production messages found all compaction methods score 2.19-2.45/5.0 on artifact tracking (remembering which files were modified). Room for improvement exists, but do not over-invest -- it is a hard, unsolved problem.

5. **SWE-Agent's lesson: simplicity wins.** A 100-line agent with good tool design scores 76.8% on SWE-bench. Tool quality and error feedback loops matter more than agent complexity. Get the edit -> validate -> fix loop working first.

6. **Cursor's two-stage approach is interesting but different.** Cursor uses a "sketch" model that generates approximate changes, then a specialized "Apply" model integrates them. This is similar to Architect/Editor but with a dedicated fine-tuned apply model. Shipyard achieves the same separation with GPT-5.4 (planning) and GPT-5.3-Codex (code editing).

## Sources

- [Aider edit formats documentation](https://aider.chat/docs/more/edit-formats.html)
- [Aider repo map with tree-sitter](https://aider.chat/2023/10/22/repomap.html)
- [Aider architect/editor pattern](https://aider.chat/2024/09/26/architect.html)
- [SWE-Agent architecture documentation](https://swe-agent.com/latest/background/architecture/)
- [SWE-Agent paper (NeurIPS 2024)](https://arxiv.org/abs/2405.15793)
- [Code Surgery: How AI Assistants Make Precise Edits](https://fabianhertwig.com/blog/coding-assistants-file-edits/)
- [OpenCode agents documentation](https://opencode.ai/docs/agents/)
- [OpenCode context management (DeepWiki)](https://deepwiki.com/sst/opencode/2.4-context-management-and-compaction)
- [OpenCode GitHub repository](https://github.com/opencode-ai/opencode)
- [Claude Code subagents documentation](https://code.claude.com/docs/en/sub-agents)
- [Cursor Agent overview](https://cursor.com/docs/agent/overview)
- [LangSmith for Agent Observability](https://ravjot03.medium.com/langsmith-for-agent-observability-tracing-langgraph-tool-calling-end-to-end-2a97d0024dfb)
- [Context compaction in agent frameworks](https://dev.to/crabtalk/context-compaction-in-agent-frameworks-4ckk)
- [How AI Coding Agents Handle Full Context Windows](https://wasnotwas.com/writing/context-compaction/)
- [AI Coding Agents 2026: Coherence Through Orchestration](https://mikemason.ca/writing/ai-coding-agents-jan-2026/)
- [Conductors to Orchestrators: Future of Agentic Coding (O'Reilly)](https://www.oreilly.com/radar/conductors-to-orchestrators-the-future-of-agentic-coding/)
- [Error Recovery and Fallback Strategies in AI Agents](https://www.gocodeo.com/post/error-recovery-and-fallback-strategies-in-ai-agent-development)
- [Aider vs OpenCode comparison (NxCode)](https://www.nxcode.io/resources/news/aider-vs-opencode-ai-coding-cli-2026)
- [OpenCode Deep Dive 2026](https://sanj.dev/post/opencode-deep-dive-2026)

---
*Feature research for: Autonomous Coding Agents*
*Researched: 2026-03-27*
