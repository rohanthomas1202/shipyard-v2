# Pitfalls Research

**Domain:** Autonomous coding agents (file editing, multi-agent orchestration, LLM tool use)
**Researched:** 2026-03-27
**Confidence:** HIGH (multiple sources converge on the same failure modes)

## Critical Pitfalls

### Pitfall 1: SEARCH Block Drift -- The LLM Edits a File It Has Not Recently Seen

**What goes wrong:**
The LLM generates a SEARCH block that does not match the current file contents. The anchor text is stale -- it reflects the file as it existed 3, 5, or 20 turns ago, not now. Aider's own failure analysis (issue #3895) confirms this is the single most frequent identifiable cause of edit failures: "the LLM generating edits based on an outdated understanding of the file's current state." The LLM also frequently proposes changes that were already applied, suggesting it cannot distinguish between "I planned this edit" and "this edit was applied."

**Why it happens:**
- Context window contains the file from an earlier turn but not its current version after intervening edits.
- Summarization/compaction removes or abbreviates file contents from older turns, so the LLM hallucinates the original text.
- Multi-agent handoff: the Planner saw version N of the file; the Coder receives a plan referencing version N, but the file is now at version N+2 from a previous edit cycle.

**How to avoid:**
- Always re-read files immediately before editing. The `read_file` tool call must happen in the same agent turn as the `edit_file` call -- never rely on file contents from a prior turn.
- Include a "freshness check" in the edit_file tool: before attempting the match, compare the SEARCH block against the actual file and reject stale edits with a clear error message that forces the agent to re-read.
- Limit the Coder to editing one file per turn, then re-reading before the next edit.

**Warning signs:**
- Rising rate of fallback matches (whitespace-insensitive, fuzzy) over time within a session.
- SEARCH blocks that match 0 lines -- the text simply is not in the file anymore.
- Agent proposing edits that are already present in the file.

**Phase to address:**
Core file editing engine (Phase 1). This is the foundation everything else depends on.

---

### Pitfall 2: Fallback Matching Applies the Wrong Edit to the Wrong Location

**What goes wrong:**
The fallback chain (exact -> whitespace-insensitive -> indentation-preserving -> fuzzy) successfully matches, but at the wrong location. Fuzzy matching via difflib finds a "close enough" block that is not the intended target -- perhaps a similarly-structured function elsewhere in the file. The edit is applied, the syntax check passes (the code is syntactically valid), but the logic is now wrong. This is worse than a failed edit because it is a silent corruption.

**Why it happens:**
- Fuzzy matching has no semantic understanding -- it matches character similarity, not intent.
- Large files with repeated patterns (multiple similar function signatures, repeated boilerplate) create ambiguous match targets.
- The fallback chain is designed to maximize edit success rate, not edit correctness.

**How to avoid:**
- Add line-number hints to the SEARCH block. The LLM should specify approximate line numbers, and the matcher should prefer matches near those lines.
- When fuzzy matching triggers, require the match ratio to exceed a high threshold (0.85+) and reject if multiple candidates score similarly.
- Log every fallback match with the match type and score. Review fuzzy matches during development -- they are the most dangerous.
- After any fuzzy match, present the diff to the Reviewer agent for validation before committing.

**Warning signs:**
- Tests pass on the edited function but a different, unrelated function starts failing.
- Fuzzy match logs show multiple candidate matches with similar scores.
- Edit applied at a line number far from where the LLM expected.

**Phase to address:**
Core file editing engine (Phase 1), with Reviewer validation added in the multi-agent phase.

---

### Pitfall 3: Context Window Saturation Degrades Edit Format Compliance

**What goes wrong:**
As the conversation grows beyond ~25k tokens of code context, the LLM starts disobeying the system prompt. It stops using the SEARCH/REPLACE format and instead outputs plain code blocks, partial diffs, or natural language descriptions of changes. Aider's documentation explicitly warns: "Filling context windows with irrelevant code can confuse models; above about 25k tokens of context, most models start to become distracted and less likely to conform to their system prompt."

**Why it happens:**
- Attention dilution: the system prompt instructions for edit formatting are at the start of the context, but the model's attention is dominated by the most recent (and most voluminous) code content.
- Accumulated tool outputs from file reads, search results, and command outputs crowd out the formatting instructions.
- The model optimizes for "being helpful" over "following format" when context pressure increases.

**How to avoid:**
- Implement aggressive context compaction: summarize old turns, prune tool outputs that are no longer relevant, keep the system prompt and the most recent 2-3 turns verbatim.
- Track token usage per turn and enforce a budget. When approaching 60% of the context window, trigger compaction before the next LLM call.
- Re-inject the edit format instructions as a "reminder" in the last user message when context exceeds a threshold.
- Use the Coder model (GPT-5.3-Codex) only for code edits with minimal context; use the Planner (GPT-5.4 with 1M context) for reasoning over the full codebase.

**Warning signs:**
- LLM responses that contain code but not in SEARCH/REPLACE blocks.
- Increasing edit parsing failures in logs.
- Token count per turn steadily increasing without compaction events.

**Phase to address:**
Context management (Phase 2-3). Must be in place before the Ship rebuild, which generates long sessions.

---

### Pitfall 4: The Multi-Agent Coordination Tax Exceeds Its Benefits

**What goes wrong:**
The Planner/Coder/Reviewer pipeline introduces coordination overhead that makes the system slower, more expensive, and more fragile than a single well-prompted agent. Research from the MAST study (1,642 execution traces across 7 frameworks) found coordination breakdowns account for 36.9% of all multi-agent failures, with overall failure rates ranging from 41% to 86.7%. Devin's team at Cognition explicitly advises: "Don't Build Multi-Agents" -- they found small models would often misinterpret instructions from large models due to slight ambiguities.

**Why it happens:**
- Natural language is lossy: the Planner's plan is interpreted by the Coder, which introduces semantic drift. The plan says "add error handling to the parse function" but the Coder adds it to a different function with a similar name.
- State serialization between agents loses nuance. TypedDict state captures structured data but not the reasoning context.
- Each agent transition is a potential failure point. 3 agents = 2 handoffs = 2x the failure surface vs. a single agent.
- Developers assume "more agents = better" without benchmarking against a single-agent baseline.

**How to avoid:**
- Build the single-agent version first (Coder only with good tools). Benchmark it. Only add Planner/Reviewer when you have evidence that the single agent fails on specific task types.
- Use typed schemas for agent handoffs, not free-form natural language. The plan should be a structured object (list of file edits with file paths, descriptions, and ordering), not a paragraph.
- Keep agent count at or below 3. Research shows diminishing returns beyond 4 agents, and your architecture already has exactly 3.
- Make the Reviewer non-blocking for simple edits (single-file, small diff). Only require full review for multi-file changes or changes exceeding N lines.

**Warning signs:**
- End-to-end task completion time is longer with multi-agent than with a single prompted agent.
- The Coder frequently asks for clarification or misinterprets the Planner's instructions.
- The Reviewer rejects edits for reasons the Planner should have caught.
- Most Reviewer passes are rubber-stamps (no meaningful feedback).

**Phase to address:**
Multi-agent orchestration (Phase 3). Build single-agent first in Phase 1-2, add multi-agent only after the single agent works.

---

### Pitfall 5: Edit Validation That Only Checks Syntax Misses Semantic Corruption

**What goes wrong:**
The agent edits a file, runs a syntax check (e.g., `python -c "import ast; ast.parse(code)"`), it passes, and the edit is committed. But the edit introduced a logic error: wrong variable name, inverted condition, deleted import that is used elsewhere, or duplicated code block. Syntax checking catches ~10% of real problems. The Columbia failure pattern study found "business logic mismatch" and "state management failures" as two of the top 9 failure patterns -- both pass syntax checks.

**Why it happens:**
- Syntax checking is easy to implement and gives a false sense of safety.
- Running the project's full test suite after every edit is slow and may not even be possible (missing dependencies, fixtures, env vars).
- The Reviewer agent, if it only sees the diff without surrounding context, cannot catch semantic errors.

**How to avoid:**
- Layer validation: (1) syntax check, (2) import resolution check (are all imports valid?), (3) scope check (does the edited function still reference variables that exist?), (4) test run if tests exist for the modified file.
- Use tree-sitter to parse the edited file and verify that the AST structure is reasonable (no orphaned functions, no duplicate definitions).
- Give the Reviewer the full file after editing (not just the diff) plus the original task description. The Reviewer should verify that the edit achieves the stated goal.
- Implement a "smoke test" tool: if the project has a test suite, run only the tests related to the edited file.

**Warning signs:**
- High syntax-check pass rate but low task completion rate.
- Tests failing after edits that passed all validation.
- Reviewer approving edits that later need to be reverted.

**Phase to address:**
Edit validation in Phase 1 (syntax), expanded in Phase 2 (tree-sitter, import checks), full validation in Phase 3 (Reviewer + test execution).

---

### Pitfall 6: The Ship Rebuild Trap -- Agent Works on Toy Examples, Collapses on Real Codebase

**What goes wrong:**
The agent handles "add a hello world endpoint" and "fix this typo" flawlessly. You point it at the Ship app -- a real codebase with multiple files, existing patterns, database models, frontend components, and cross-file dependencies -- and it falls apart. It reimplements utilities that already exist, creates files in the wrong directories, breaks existing imports, and produces code that is structurally inconsistent with the rest of the project. The Columbia study explicitly identifies "codebase awareness and refactoring issues" as a top failure pattern: "agents lose context in larger projects."

**Why it happens:**
- The agent's codebase map is too shallow. Listing file names is not enough -- the agent needs to understand the relationships between files, the project's conventions, and the existing abstractions.
- The agent treats each task as independent, ignoring the architectural context. It writes a new database utility function instead of using the existing ORM pattern.
- Test-driven development is the bridge between "works in isolation" and "works in context," but most agent builders skip writing integration tests for the agent itself.
- The Ship rebuild requires sustained multi-turn coherence across many files -- the hardest possible test for context management.

**How to avoid:**
- Build the tree-sitter repo map early and make it a first-class tool. The map should include function signatures, class hierarchies, import graphs, and file-level summaries.
- Inject project conventions as context: "This project uses SQLAlchemy ORM, follows the repository pattern, and organizes routes in /api/v1/". The agent should read and internalize existing patterns before writing new code.
- Test the agent on progressively harder tasks before the Ship rebuild: single-file edit -> multi-file edit -> new feature requiring new file + imports -> refactoring existing code. Each level exposes different failure modes.
- Document every human intervention during the Ship rebuild. The spec requires this -- treat it as the primary output, not an afterthought. The intervention log IS the comparative analysis data.

**Warning signs:**
- Agent creates new files instead of editing existing ones.
- Agent imports libraries that are not in the project's dependencies.
- Agent duplicates existing utility functions instead of discovering and using them.
- Agent creates code that works in isolation but breaks when integrated.

**Phase to address:**
Codebase mapping in Phase 2, progressive testing throughout, Ship rebuild as the final integration phase (Phase 5+).

---

### Pitfall 7: LLM Tool Call Hallucination -- Inventing Parameters, Fabricating Success

**What goes wrong:**
The LLM calls tools with hallucinated parameters: file paths that do not exist, function names that are not in the codebase, command-line flags that are not real. Worse, after a tool call fails, the LLM may fabricate a success response and continue as if the operation succeeded. Research shows tool-calling hallucinations increase with the number of available tools, and 20% of package recommendations by LLMs are fabricated.

**Why it happens:**
- The LLM has seen similar tool interfaces in training data and pattern-matches to plausible-but-wrong parameter values.
- With many tools available, the model sometimes invokes the wrong tool or invents parameters by blending two tool schemas.
- Error messages from failed tool calls may be vague, allowing the LLM to misinterpret the failure and proceed.

**How to avoid:**
- Validate every tool call before execution: check that file paths exist, command names are real, and required parameters are present and correctly typed.
- Return structured, unambiguous error messages. Not "operation failed" but "file /src/utils/helper.py does not exist. Files in /src/utils/: [auth.py, db.py, formatting.py]."
- Keep the tool count small (8-10 max). Your spec lists 8 tools -- this is the right number. Do not add more without removing others.
- Implement idempotency checks: if the agent tries to create a file that already exists, or edit a file that was not read in this turn, reject immediately with a clear message.

**Warning signs:**
- Tool calls with file paths that do not exist on disk.
- Agent claiming a command succeeded when the output shows an error.
- Agent using tool parameters that are not in the tool schema.
- Agent calling the same tool repeatedly with the same failing parameters (retry loop).

**Phase to address:**
Tool system design (Phase 1). Every tool must validate inputs and return structured outputs from day one.

---

### Pitfall 8: Tracing Captures Everything But Reveals Nothing

**What goes wrong:**
LangSmith is wired up, traces are flowing, every LLM call and tool invocation is captured. But when an edit fails or the agent produces wrong output, the trace is a wall of nested spans that takes 20+ minutes to manually parse. The LangChain team acknowledges this: "Deep agents run for minutes, span dozens or hundreds of steps... the traces produced can contain far more information than a human can easily scan or reason about."

**Why it happens:**
- Tracing is treated as a logging mechanism rather than a debugging tool. Everything is captured at the same granularity, so nothing stands out.
- No custom metadata is attached to spans: which file was edited, what the match type was (exact vs. fuzzy), what the token count was at this step.
- Error traces look the same as success traces at the span level -- you have to read the content of each span to find the failure.

**How to avoid:**
- Add structured metadata to every trace span: `{file: "path", edit_type: "search_replace", match_type: "fuzzy", match_score: 0.87, token_count: 45000, agent: "coder"}`.
- Create custom LangSmith tags for failure categories: "edit_match_failed", "syntax_check_failed", "reviewer_rejected", "tool_hallucination".
- Build a trace summary that extracts the key decision points: which files were read, which edits were attempted, which succeeded/failed, and what the final outcome was.
- Design traces for the two required shared links: one showing a clean execution path, one showing error recovery. Build the "error recovery" trace first -- it is more informative and harder to fake.

**Warning signs:**
- You have traces but cannot answer "why did this edit fail?" within 2 minutes.
- All traces look the same regardless of outcome.
- No one reviews traces because they are too long to be useful.
- The required shared trace links are an afterthought produced at the end.

**Phase to address:**
Tracing setup (Phase 1 -- basic), enhanced with structured metadata (Phase 2-3), trace analysis for Ship rebuild (Phase 5).

---

### Pitfall 9: Git Rollback Strategy That Loses Valid Work

**What goes wrong:**
The agent makes 5 edits across 3 files. Edit 4 introduces a bug. The rollback strategy reverts to the pre-task git state, discarding edits 1-3 which were correct. Alternatively, the in-memory snapshot system and the git-based system get out of sync: the in-memory state shows file version N, but git has version N-2 because a rollback happened.

**Why it happens:**
- Rollback is implemented as all-or-nothing (revert to last clean state) rather than per-edit granular rollback.
- Two rollback systems (git + in-memory snapshots) with no synchronization invariant.
- The agent does not commit between individual edits, so there is no git state to roll back to between edits 3 and 4.

**How to avoid:**
- Commit after each successful edit (like Aider does), not after each task. This gives per-edit rollback granularity via git.
- Use in-memory snapshots for speed during the edit-retry cycle, but always reconcile with git state at task boundaries.
- Implement a clear state invariant: "the in-memory file state and the git working tree MUST be identical at the start and end of every agent turn."
- Test the rollback path as thoroughly as the happy path. Create test scenarios where edit 3 of 5 fails and verify that edits 1-2 are preserved.

**Warning signs:**
- After rollback, files contain changes that should have been reverted (or are missing changes that should have been kept).
- Agent re-reads a file after rollback and finds unexpected content.
- In-memory state diverges from what `git diff` shows.

**Phase to address:**
File editing and git integration (Phase 1). Must be solid before multi-file edits are attempted.

---

## Technical Debt Patterns

| Shortcut | Immediate Benefit | Long-term Cost | When Acceptable |
|----------|-------------------|----------------|-----------------|
| Whole-file rewrite instead of surgical edit | Always "works" -- no match failures | Destroys git history, scales terribly with file size, violates spec's core requirement | Never -- the spec explicitly prohibits this |
| Skipping the Reviewer agent for speed | 30-40% faster task completion | Silent errors accumulate; no safety net for fuzzy match misapplications | Only for single-line edits in files under 50 lines |
| Hardcoded context window limit | Simple to implement | Breaks when switching models or when OpenAI changes token limits | Only in prototype; replace with model-aware limits |
| Storing full file contents in LangGraph state | Easy state management | State bloats quadratically with files in context; serialization slows down | Never -- store file paths and read on demand |
| Skipping tree-sitter repo map | Faster to build without it | Agent has no codebase awareness; will fail on multi-file tasks and Ship rebuild | Only in Phase 1 prototype; must add by Phase 2 |
| Using print-based debugging instead of LangSmith | Faster during development | No trace history, no shareable links, have to redo for submission | Never -- spec requires LangSmith traces from day one |

## Integration Gotchas

| Integration | Common Mistake | Correct Approach |
|-------------|----------------|------------------|
| OpenAI API (GPT-5.4/5.3-Codex) | Not handling rate limits or token count errors; assuming unlimited context means unlimited useful context | Implement exponential backoff; track actual token usage per call; monitor for degraded output quality before hitting hard limits |
| LangGraph state | Storing mutable objects in state that get modified by reference across agent boundaries | Use immutable state updates (return new state dicts, never mutate in place); use reducer functions for list fields (messages, edits_made) |
| LangSmith tracing | Assuming auto-tracing captures enough detail; not adding project/run metadata | Add custom metadata (file paths, edit types, match scores) to every span; tag runs with task type and outcome |
| Git operations from agent | Running git commands without checking for uncommitted changes; race conditions between agent edits and git operations | Always check `git status` before operations; use a lock/mutex around git operations; commit after each successful edit |
| tree-sitter parsing | Assuming tree-sitter supports all languages equally; not handling parse errors gracefully | Start with Python/JS/TS support only; gracefully fall back to regex-based parsing for unsupported languages |
| FastAPI server | Not handling long-running agent tasks; request timeouts killing agent mid-edit | Use background tasks or WebSocket connections for agent execution; never run agent synchronously in a request handler |

## Performance Traps

| Trap | Symptoms | Prevention | When It Breaks |
|------|----------|------------|----------------|
| Re-reading entire files on every edit | Increasing latency as files get larger | Cache file contents in-memory; only re-read if file was modified since last read | Files over 1000 lines |
| Full codebase map regeneration per turn | 5-10 second delays between agent turns | Generate map once at session start; incrementally update only changed files | Repos with 100+ files |
| Unbounded message history in LangGraph state | Token usage grows quadratically per turn; eventually exceeds context window | Implement sliding window + summarization; compact after every N turns | After 15-20 turns in a session |
| Synchronous git operations during edit loop | Each commit adds 200-500ms; 10 edits = 2-5 seconds of git overhead | Batch commits at task boundaries; use in-memory snapshots for intermediate state | Tasks with 5+ edits |
| LangSmith trace upload blocking agent loop | Agent pauses to upload traces synchronously | Use async trace upload (LangSmith supports this by default, but verify it is not configured to flush synchronously) | High-frequency tool calls |

## Security Mistakes

| Mistake | Risk | Prevention |
|---------|------|------------|
| Agent executing arbitrary shell commands from LLM output without sandboxing | LLM hallucinates `rm -rf /` or `curl malicious-url \| bash` | Whitelist allowed commands; run in a sandboxed environment; require confirmation for destructive commands |
| Storing API keys in LangGraph state (which gets traced to LangSmith) | API keys appear in trace logs visible to anyone with the shared trace link | Never put secrets in state; use environment variables; scrub sensitive data from trace metadata |
| Agent reading files outside the project directory | LLM requests `read_file("/etc/passwd")` or `~/.ssh/id_rsa` | Enforce a project root boundary in every file operation tool; reject paths outside project root |
| Trusting LLM-generated package install commands | Agent runs `pip install malicious-package` (20% of LLM package recommendations are fabricated) | Do not allow the agent to install packages; require human approval for dependency changes |

## UX Pitfalls

| Pitfall | User Impact | Better Approach |
|---------|-------------|-----------------|
| No progress indication during long agent runs | User thinks agent is stuck; kills process and loses work | Stream agent status: "Reading file X...", "Editing line 42 of Y...", "Running syntax check..." |
| Showing raw LLM output including format tokens | User sees `<<<<<<< SEARCH` blocks in terminal output | Parse and display human-readable summaries: "Edited function parse_config in config.py (lines 42-58)" |
| No clear indication of what was changed | User does not know what to review | Show a colored diff after each edit, like git diff |
| Error messages that expose internal state | User sees LangGraph state dumps or stack traces | Translate errors to actionable messages: "Edit failed: could not find the target code block. Try providing more context." |
| Agent silently continuing after failures | User thinks task succeeded when it partially failed | Explicitly report partial failures: "Completed 3 of 5 edits. Edit 4 failed: [reason]. Edits 1-3 were committed." |

## "Looks Done But Isn't" Checklist

- [ ] **File editing:** Agent produces SEARCH/REPLACE output -- verify the fallback chain actually handles whitespace variation, not just exact matches. Test with files that have mixed tabs/spaces and trailing whitespace.
- [ ] **Edit validation:** Syntax check passes -- verify it also catches missing imports, undefined variables, and duplicate function definitions. AST parse is not enough.
- [ ] **Multi-agent handoff:** Planner produces a plan, Coder executes it -- verify the plan is structured (not prose) and the Coder does not silently deviate from it.
- [ ] **Context management:** Summarization is implemented -- verify that summarized turns do not lose critical file state information that the next edit depends on.
- [ ] **Codebase map:** Tree-sitter map is generated -- verify it updates incrementally when files change, not just at session start.
- [ ] **Git rollback:** Rollback reverts a failed edit -- verify it does not also revert successful edits from the same task. Test the 3-of-5-edits-succeed scenario.
- [ ] **LangSmith traces:** Traces appear in the dashboard -- verify they contain useful metadata (file paths, match types, token counts), not just raw LLM input/output.
- [ ] **Ship rebuild:** Agent creates the project structure -- verify it follows the original Ship app's patterns, not the agent's "preferred" patterns. Compare directory structure, naming conventions, and architectural choices.
- [ ] **Comparative analysis:** Seven sections are written -- verify they contain honest failure documentation, not just "the agent did great." The spec heavily weights honest failure analysis.
- [ ] **Demo video:** Agent performs a task on camera -- verify it shows a real task on a real codebase, not a pre-rehearsed toy example. Show at least one failure and recovery.

## Recovery Strategies

| Pitfall | Recovery Cost | Recovery Steps |
|---------|---------------|----------------|
| SEARCH block drift (stale edits) | LOW | Force file re-read; clear conversation context; retry edit |
| Fuzzy match at wrong location | MEDIUM | Git revert last commit; add line-number hints; re-read file; retry with stricter matching |
| Context window saturation | LOW | Trigger compaction; drop irrelevant files; /clear conversation; re-inject only essential context |
| Multi-agent coordination failure | MEDIUM | Fall back to single-agent mode for the failing task; log the coordination failure for later analysis |
| Edit validation miss (semantic error) | HIGH | Run full test suite to identify scope of damage; git revert to last known good state; re-approach with Reviewer oversight |
| Ship rebuild divergence | HIGH | Stop and audit; compare agent output against original app structure; create a "conventions" context document; restart the divergent section |
| Tool call hallucination | LOW | Return clear error with available options; agent self-corrects on next turn in most cases |
| Tracing blind spots | MEDIUM | Retrofit metadata to spans; create custom tags; this is easier to fix retroactively than most pitfalls |
| Git rollback losing valid work | HIGH | Manual git cherry-pick of valid commits; implement per-edit commits going forward to prevent recurrence |

## Pitfall-to-Phase Mapping

| Pitfall | Prevention Phase | Verification |
|---------|------------------|--------------|
| SEARCH block drift | Phase 1: File editing engine | Unit tests with multi-edit sequences where files change between edits |
| Fuzzy match misapplication | Phase 1: File editing engine | Test with files containing repeated patterns; verify match location correctness |
| Context window saturation | Phase 2: Context management | Monitor token counts across 20+ turn sessions; verify format compliance does not degrade |
| Multi-agent coordination tax | Phase 3: Multi-agent orchestration | Benchmark multi-agent vs single-agent on the same 10 tasks; multi-agent must win on at least 7 |
| Edit validation gaps | Phase 1 (syntax) + Phase 2 (tree-sitter) + Phase 3 (Reviewer) | Inject known semantic errors; verify detection rate exceeds 80% |
| Ship rebuild trap | Phase 2 (codebase map) + Phase 4-5 (progressive testing) | Track human interventions; target fewer than 20 per full rebuild |
| Tool call hallucination | Phase 1: Tool system | Fuzz test tools with invalid inputs; verify all are rejected with clear errors |
| Tracing blind spots | Phase 1 (basic) + Phase 3 (metadata) | Can you answer "why did this edit fail?" from the trace alone in under 2 minutes? |
| Git rollback data loss | Phase 1: Git integration | Test scenario: 5 edits, edit 3 fails, verify edits 1-2 preserved and edits 4-5 not attempted |

## Sources

- [Aider file editing troubleshooting](https://aider.chat/docs/troubleshooting/edit-errors.html) -- official documentation on SEARCH/REPLACE failures
- [Aider edit failure analysis (issue #3895)](https://github.com/Aider-AI/aider/issues/3895) -- empirical analysis of edit format failures
- [Aider edit formats documentation](https://aider.chat/docs/more/edit-formats.html) -- fallback chain details
- [9 Critical Failure Patterns of Coding Agents (Columbia DAPLab)](https://daplab.cs.columbia.edu/general/2026/01/08/9-critical-failure-patterns-of-coding-agents.html) -- research study across coding agent failure modes
- [The Multi-Agent Trap (Towards Data Science)](https://towardsdatascience.com/the-multi-agent-trap/) -- MAST study with 1,642 execution traces
- [Don't Build Multi-Agents (Cognition/Devin)](https://cognition.ai/blog/dont-build-multi-agents) -- production experience from Devin team
- [Multi-agent workflows often fail (GitHub Blog)](https://github.blog/ai-and-ml/generative-ai/multi-agent-workflows-often-fail-heres-how-to-engineer-ones-that-dont/) -- engineering patterns for reliable multi-agent systems
- [Reducing Tool Hallucination via Reliability Alignment](https://arxiv.org/html/2412.04141v1) -- research on tool-calling hallucinations
- [LLM Hallucinations in Practical Code Generation (ACM)](https://dl.acm.org/doi/10.1145/3728894) -- empirical study on code hallucination patterns
- [Debugging Deep Agents with LangSmith](https://blog.langchain.com/debugging-deep-agents-with-langsmith/) -- official LangChain guidance on trace analysis
- [SWE Context Bench](https://arxiv.org/html/2602.08316) -- evidence drop finding (50-70% of relevant context lost)
- [Context window overflow (AWS)](https://aws.amazon.com/blogs/security/context-window-overflow-breaking-the-barrier/) -- context management strategies
- [How and when to build multi-agent systems (LangChain)](https://blog.langchain.com/how-and-when-to-build-multi-agent-systems/) -- official guidance on agent architecture decisions

---
*Pitfalls research for: Autonomous coding agent (Shipyard)*
*Researched: 2026-03-27*
