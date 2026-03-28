# Pre-Search: Shipyard

**Author:** Rohan Thomas
**Date:** 2026-03-27
**Project:** Shipyard -- An autonomous coding agent for surgical file editing

---

## Phase 1: Open Source Research

### Question 1: For each agent studied

#### Aider -- File Editing Architecture

**Source code examined:** `aider/coders/editblock_coder.py` (edit block parsing and application), `aider/coders/editblock_prompts.py` (LLM prompt templates for search/replace format), `aider/repomap.py` (tree-sitter-based repository mapping with PageRank ranking).

**How it handles file editing:** Aider uses search/replace blocks with git merge conflict-style markers (`<<<<<<< SEARCH` / `=======` / `>>>>>>> REPLACE`). The LLM generates a SEARCH block containing the exact code to find, and a REPLACE block containing the replacement. Aider supports 6 edit formats total (whole, diff, diff-fenced, udiff, editor-diff, editor-whole), but the diff (search/replace) format is the proven winner -- switching GPT-4 Turbo from whole-file to diff format raised benchmark success rates from 26% to 59%. The critical tradeoff is that LLMs frequently disobey format instructions, producing malformed output. Aider mitigates this with robust parsing that tolerates minor formatting errors. The primary failure mode is the SEARCH block not matching any content in the file, which triggers a retry with more context.

**How it manages context across turns:** Aider builds a repository map using tree-sitter to parse source files into ASTs, extracting function signatures, class definitions, and import statements. These symbols are ranked using a PageRank-inspired algorithm based on reference frequency across the codebase. The resulting map gives the LLM whole-repository awareness (what files exist, what they contain) without consuming entire file contents. This is critical for large codebases where including all files would exceed context limits.

**How it handles failed tool calls and unexpected output:** Aider auto-commits via git before every edit, creating atomic rollback points. If a SEARCH block fails to match, Aider re-reads the file and retries with additional surrounding context. If the LLM produces output in the wrong format entirely, Aider's parser attempts recovery by looking for partial markers. The git-first approach means any corruption can be reverted instantly.

**What Shipyard borrows:** The search/replace block format with the 4-tier fallback matching chain (exact match -> whitespace-insensitive -> indentation-preserving -> fuzzy matching). Also the tree-sitter repo map concept for codebase awareness, and the git auto-commit pattern for atomic rollback.

**What Shipyard does differently:** Shipyard replaces Aider's `difflib.SequenceMatcher` with `rapidfuzz` (C++ backend, MIT-licensed) for the fuzzy matching tier -- significantly faster for large files. Aider's two-model architect/editor pattern is expanded into a 3-agent LangGraph pipeline (Planner/Coder/Reviewer) with explicit state transitions and approval gates, rather than Aider's implicit model switching.

#### SWE-Agent -- Tool Design Philosophy

**Source code examined:** `swe_agent/tools/` (tool implementations and the Agent-Computer Interface), `swe_agent/agent/` (agent loop and tool dispatch), ACI design documentation.

**How it handles file editing:** SWE-Agent uses line-range editing via an `edit` command that specifies start line, end line, and replacement content. Files are viewed through 100-line sliding windows to prevent context overflow. Line numbers are annotated in all file views so the agent can reference specific locations precisely. The key tradeoff is simplicity vs. robustness -- line-range editing is straightforward to implement but fragile when line numbers drift after prior edits in the same file.

**How it manages context across turns:** SWE-Agent's windowed file viewer is the primary context management mechanism. Instead of loading entire files, the agent sees 100 lines at a time and can scroll up/down. This prevents context window overflow but requires the agent to navigate files manually. Line-number annotations give the agent precise location awareness without needing to count lines.

**How it handles failed tool calls and unexpected output:** SWE-Agent runs a built-in linter after every edit that automatically rejects syntactically invalid changes before the agent moves on. This catches errors at the source rather than discovering them later via test failures. Docker container isolation (via SWE-ReX) provides a safety boundary -- if the agent corrupts the environment, the container can be reset without affecting the host system.

**What Shipyard borrows:** Absolute file paths only -- no relative paths eliminates an entire class of "file not found" errors. Post-edit syntax validation is adopted directly (Shipyard uses `ast.parse` for Python, bracket matching for other languages). The core insight that tool quality matters more than prompt quality informs Shipyard's tool design: well-designed tools with clear error messages reduce the need for elaborate prompts. The edit-test-fix loop (edit code, run tests, fix failures) becomes the standard agent cycle.

**What Shipyard does differently:** Anchor-based search/replace replaces SWE-Agent's line-range editing -- search/replace is robust to line number drift because it matches content, not positions. Git-based rollback replaces Docker container isolation -- lighter weight, no container overhead, and sufficient for a single-user agent. Shipyard's Reviewer agent replaces SWE-Agent's built-in linter with a more comprehensive validation step that includes semantic review, not just syntax checking.

#### OpenCode -- Context Management

**Source code examined:** `opencode/agent/` (dual-agent architecture), `opencode/session/` (SQLite session persistence), context management modules including the auto-compaction system.

**How it handles file editing:** OpenCode delegates file editing to the underlying LLM, using diff-based editing formats. The editing mechanism itself is less novel than OpenCode's context management -- OpenCode's contribution is in knowing *when* and *what* to edit based on preserved context, rather than *how* to edit.

**How it manages context across turns:** OpenCode's auto-compact system is its standout feature. When the conversation approaches ~75% of the context window, OpenCode automatically summarizes older turns while preserving five key categories: (1) the original goal/task description, (2) system instructions and constraints, (3) discoveries made during exploration, (4) work accomplished so far, and (5) currently relevant file contents. This structured compaction ensures the agent retains critical information even as the raw conversation is condensed. Session state persists across terminal restarts via SQLite, so work is never lost.

**How it handles failed tool calls and unexpected output:** OpenCode uses event-driven messaging between agents with typed events. When a tool call fails, the failure event is routed to the appropriate agent with structured error information. The dual-agent architecture (Plan agent + Build agent) means the planning agent can re-analyze the situation without the build agent's accumulated errors polluting the planning context.

**What Shipyard borrows:** The structured compaction approach with 5 preserved categories maps directly to Shipyard's context management strategy -- summarize old turns, keep recent turns verbatim, always preserve the task goal and key discoveries. The auto-trigger at a configurable threshold (~75% of practical context budget) prevents reactive "context full" errors. SQLite session persistence maps to LangGraph's checkpointer pattern -- both solve the same problem of maintaining state across sessions.

**What Shipyard does differently:** LangGraph's native state management replaces OpenCode's custom event bus -- LangGraph provides typed state schemas, automatic state transitions, and built-in checkpointing. Shipyard is OpenAI-only (GPT-5.4 + GPT-5.3-Codex) rather than OpenCode's multi-provider support, which simplifies the model interface layer. OpenCode's MCP/ACP integration scope is broader than Shipyard needs for its focused tool set.

---

### Question 2: File editing strategy choice and failure modes

**Strategy chosen:** Anchor-based replacement (search/replace blocks) with a 4-tier fallback matching chain.

The agent generates a SEARCH block containing the exact code to find in a target file, paired with a REPLACE block containing the new code. The editing engine locates the SEARCH content in the file and substitutes it with the REPLACE content.

**The 4-tier fallback chain:**

| Tier | Method | When It Activates |
|------|--------|-------------------|
| 1 | **Exact string match** | Default -- SEARCH block matches file content byte-for-byte |
| 2 | **Whitespace-insensitive** | Exact fails -- normalize whitespace (collapse runs, ignore trailing) before matching |
| 3 | **Indentation-preserving** | Whitespace-insensitive fails -- strip leading indentation before matching, reapply original indent to REPLACE block |
| 4 | **Fuzzy matching (rapidfuzz)** | Indentation-preserving fails -- find best fuzzy match above threshold (~0.7 similarity ratio) |

**Why not the alternatives:**

- **Unified diff (git-style patches):** LLMs struggle to produce well-formed diffs consistently. Line numbers in diffs must be exact, and a single off-by-one error corrupts the entire patch. Aider's data shows search/replace is significantly more reliable with current LLMs (Shipyard.pdf Section: File Editing lists this as a researched strategy).
- **Line-range replacement:** Fragile when line numbers drift -- if a prior edit in the same file added or removed lines, all subsequent line-range references become invalid. SWE-Agent uses this approach but mitigates by re-reading the file before every edit. Search/replace avoids the problem entirely by matching content, not positions.
- **AST-based editing:** Maximally precise but language-specific -- requires a separate parser for every target language. Explicitly out of scope per project requirements (Shipyard.pdf: "anchor-based replacement: use unique string anchors within the file to locate and replace specific blocks").

**Failure modes and recovery:**

1. **All tiers fail (no match found):** Roll back via git snapshot. Re-read the target file to get fresh content. Return error to the agent with the closest partial matches found so it can generate a corrected SEARCH block with accurate content.
2. **Multiple fuzzy matches found:** Reject the edit and request more surrounding context from the LLM. The SEARCH block must be expanded to include enough unique context to disambiguate (requirement EDIT-08).
3. **Syntax error after successful edit:** Validate with `ast.parse` for Python, bracket/indentation matching for other languages. If syntax is invalid, roll back immediately and return the syntax error to the agent (requirement EDIT-03).
4. **Stale file content in SEARCH block:** The engine re-reads the file from disk before every match attempt, ensuring the SEARCH block is compared against the current file state -- not a cached version from a previous turn.

---

## Phase 2: Architecture Design

### Question 3: System diagram

```mermaid
flowchart TD
    User["User Instruction (CLI)"]
    CLI["CLI Client (httpx)"]
    API["FastAPI Server (uvicorn)"]
    LG["LangGraph State Machine"]

    subgraph AgentPipeline["Agent Pipeline"]
        Planner["Planner Agent\n(GPT-5.4)\nRead-only tools:\nread_file, list_files,\nsearch_code, codebase_map"]
        Coder["Coder Agent\n(GPT-5.3-Codex)\nFull tools:\nedit_file, create_file,\nrun_command + all read tools"]
        Reviewer["Reviewer Agent\n(GPT-5.4)\nRead + execute tools:\nread_file, run_command,\nsearch_code"]
    end

    subgraph EditEngine["Edit Engine (Safety Layer)"]
        Parse["Parse SEARCH/REPLACE Block"]
        Reread["Re-read Target File"]
        Tier1["Tier 1: Exact Match"]
        Tier2["Tier 2: Whitespace-Insensitive"]
        Tier3["Tier 3: Indentation-Preserving"]
        Tier4["Tier 4: Fuzzy (rapidfuzz)"]
        Apply["Apply Replacement"]
        Syntax["Syntax Validation\n(ast.parse / bracket matching)"]
        Snapshot["Git Snapshot\n(auto-commit)"]
    end

    Decision{"Reviewer\nApproves?"}
    RetryCheck{"Retries\n< 3?"}

    User --> CLI
    CLI -->|"HTTP POST /run"| API
    API --> LG
    LG --> Planner
    Planner -->|"Structured plan"| Coder
    Coder -->|"Edit results + files"| Reviewer
    Reviewer --> Decision

    Decision -->|"Yes"| Result["Return Result to User"]
    Decision -->|"No"| RetryCheck
    RetryCheck -->|"Yes"| Coder
    RetryCheck -->|"No, max retries"| Escalate["Escalate to User"]

    Coder -.->|"edit_file call"| Parse
    Parse --> Reread
    Reread --> Tier1
    Tier1 -->|"No match"| Tier2
    Tier2 -->|"No match"| Tier3
    Tier3 -->|"No match"| Tier4
    Tier1 -->|"Match"| Apply
    Tier2 -->|"Match"| Apply
    Tier3 -->|"Match"| Apply
    Tier4 -->|"Match"| Apply
    Tier4 -->|"No match"| Rollback["Rollback via Git\nRe-read file\nReturn error to agent"]
    Apply --> Syntax
    Syntax -->|"Valid"| Snapshot
    Syntax -->|"Invalid"| Rollback
    Snapshot -->|"Success + tier used"| Coder
    Rollback -->|"Error + closest matches"| Coder

    LG -.->|"LangSmith auto-trace"| Trace["LangSmith\n(every node, tool call,\nLLM invocation)"]

    style EditEngine fill:#f9f3e8,stroke:#d4a843
    style AgentPipeline fill:#e8f0f9,stroke:#4380d4
    style Rollback fill:#fde8e8,stroke:#d44343
    style Result fill:#e8fde8,stroke:#43d443
```

The diagram shows the full flow from user instruction through the CLI client, FastAPI server, and LangGraph state machine into the three-agent pipeline. The error branch is shown in the Edit Engine: when all matching tiers fail or syntax validation fails, the system rolls back via git snapshot and returns structured error information to the Coder agent for retry. LangSmith traces the entire execution automatically.

---

### Question 4: File editing strategy step by step

The file editing mechanism executes the following steps every time the Coder agent calls the `edit_file` tool:

1. **Agent generates SEARCH/REPLACE block.** The Coder agent (GPT-5.3-Codex) produces a block containing the exact code to find (SEARCH) and the replacement code (REPLACE), along with the target file path.

2. **Engine re-reads the target file from disk.** This prevents stale context -- even if the agent's view of the file is from a previous turn, the engine always works with the current file state (requirement EDIT-06).

3. **Create git snapshot.** Auto-commit the file's current state before any modification. This creates an atomic rollback point.

4. **Attempt Tier 1: Exact match.** Search for the SEARCH block as a literal string in the file. If found exactly once, proceed to step 9.

5. **Attempt Tier 2: Whitespace-insensitive match.** Normalize whitespace in both the SEARCH block and file content (collapse runs of spaces/tabs, ignore trailing whitespace on lines). If found exactly once, proceed to step 9.

6. **Attempt Tier 3: Indentation-preserving match.** Strip all leading indentation from both the SEARCH block and file content before comparing. If found exactly once, record the original indentation for reapplication. Proceed to step 9.

7. **Attempt Tier 4: Fuzzy match (rapidfuzz).** Scan the file for the best fuzzy match above the similarity threshold (~0.7). Use `rapidfuzz.fuzz.ratio` for scoring. If exactly one match above threshold is found, proceed to step 9.

8. **All tiers fail.** Roll back to the git snapshot. Return an error to the agent containing: the failure reason, the closest partial matches found (if any), and a suggestion to re-read the file. The agent can then re-read the file and generate a corrected SEARCH block.

9. **Check for ambiguous matches.** At any tier, if multiple matches are found, reject the edit. Return an error requesting the agent provide more surrounding context to disambiguate (requirement EDIT-08).

10. **Apply the replacement.** Substitute the matched content with the REPLACE block. If matched via Tier 3, reapply the original indentation to each line of the replacement.

11. **Run syntax validation.** For Python files: `ast.parse()`. For JavaScript files: `esprima.parseScript()`. For other files: bracket/parenthesis/brace matching and indentation consistency checks (requirement EDIT-03).

12. **If syntax invalid:** Roll back to the git snapshot. Return the syntax error details to the agent.

13. **If syntax valid:** Commit a new git snapshot with the edit. Return success to the agent, including which tier matched and the line range affected.

**When the agent gets the location wrong:** If the SEARCH block contains code that does not exist anywhere in the target file, all four tiers fail in sequence. The engine returns an error with diagnostic information -- the closest partial matches it found during the fuzzy matching phase. This tells the agent "here is what the file actually contains near what you were looking for." The agent then uses `read_file` to get fresh file contents and generates a corrected SEARCH block. This self-correcting cycle typically resolves within 1-2 retries.

---

### Question 5: Multi-agent design

**Orchestration model:** LangGraph StateGraph with a typed `AgentState` (TypedDict). Three agent nodes -- Planner, Coder, Reviewer -- connected by conditional edges that route based on the Reviewer's approval decision.

**Agent roles and tool access:**

| Agent | Model | Tools | Purpose |
|-------|-------|-------|---------|
| **Planner** | GPT-5.4 | `read_file`, `list_files`, `search_code`, `codebase_map` (read-only) | Analyzes the task, reads relevant code, produces a structured step-by-step plan |
| **Coder** | GPT-5.3-Codex | All tools including `edit_file`, `create_file`, `run_command` | Executes each plan step by making surgical edits, creating files, running commands |
| **Reviewer** | GPT-5.4 | `read_file`, `run_command`, `search_code` (read + execute) | Reads modified files, runs tests, validates edits against the plan. Approves or sends back with feedback |

**How agents communicate:** All communication happens through the shared LangGraph state object. The state contains:
- `messages`: Full conversation history (system + human + AI messages)
- `plan`: Structured plan object (list of steps with file targets, produced by Planner)
- `edits_made`: List of edit results (file, tier used, success/failure, diff)
- `review_feedback`: Reviewer's assessment (approved/rejected + specific feedback)
- `files_in_context`: Set of files currently loaded in the agent's working set
- `codebase_map`: Tree-sitter repo map for whole-project awareness

Agents do not call each other directly. The LangGraph state machine manages transitions: Planner writes the plan to state, Coder reads the plan from state and writes edits, Reviewer reads edits from state and writes approval/feedback.

**How outputs are merged:** The Coder's edits accumulate in `state.edits_made` as a list. Each edit records the file path, the SEARCH/REPLACE blocks, the matching tier used, and the result (success/failure). The Reviewer reads the final file state from disk (not the edit log) to validate correctness -- this ensures the review is based on actual outcomes, not intentions. The final output returned to the user is the last approved state: all files modified, tests passing, reviewer approved.

**Conflict resolution:** If the Reviewer rejects, the Coder receives specific feedback (which file, what is wrong, what to fix) and retries. After 3 rejection cycles, the system escalates to the user rather than looping indefinitely.

---

### Question 6: Context injection spec -- types and format

**Types of injectable context:**

| Type | Example | Format |
|------|---------|--------|
| **Project specifications** | Shipyard.pdf requirements, API contracts | Markdown or plain text |
| **API schemas** | OpenAPI spec, JSON Schema definitions | JSON or YAML, converted to markdown summary |
| **Test results** | pytest output, test failure traces | Plain text (stdout/stderr capture) |
| **Previous agent outputs** | Results from a prior session or task | Structured markdown (plan + results) |
| **Codebase map** | tree-sitter repo map | Auto-generated markdown (symbols + file paths) |
| **Custom documents** | Design docs, style guides, conventions | Markdown |

**Injection format:** All injected context is converted to plain text or markdown and inserted as content within the system message. Each injected item is wrapped with clear delimiters:

```
--- INJECTED CONTEXT: [filename] ---
[content]
--- END CONTEXT ---
```

**Injection points:**
- **At session start:** Via CLI flag `--context file.md` or API parameter. The context is prepended to the first agent invocation's system prompt.
- **Mid-session:** Via API endpoint `POST /inject-context` with the file content. The context is added to the LangGraph state and included in the next agent invocation.

---

### Question 7: Context injection spec -- lifecycle and size management

**Lifecycle:** Injected context persists in the LangGraph session state via the checkpointer (SQLite in development, Postgres in production). The context survives server restarts because the checkpointer serializes the full state including injected content. When context compaction triggers (at ~75% of the practical token budget), injected context is summarized along with older conversation turns -- but the key facts and constraints from the injected documents are preserved in the compacted summary.

**Size management:** Large injected files are summarized on injection using GPT-5.4 Mini (cheapest model for non-reasoning work). The summary preserves: key requirements, constraints, API signatures, and referenced identifiers. The original file content is stored in session metadata (not in the active context window) so the agent can request a re-read of specific sections if the summary loses critical details.

**Re-injection:** If an agent's tool call references a requirement or constraint that was lost during compaction, the orchestrator can re-inject the relevant section from the stored original. This is triggered by the agent explicitly calling a `get_context` function with the document name and section identifier.

---

### Question 8: Additional tools

Shipyard's agent has access to 8 tools, each registered as a LangGraph ToolNode:

1. **`read_file`** -- Reads file contents (full file or specific line range) from the target codebase using absolute paths, returning the content with line number annotations.

2. **`edit_file`** -- Applies an anchor-based search/replace edit to a target file using the 4-tier fallback matching chain (exact, whitespace-insensitive, indentation-preserving, fuzzy), with automatic syntax validation and git rollback on failure.

3. **`create_file`** -- Creates a new file at the specified absolute path with the given contents, refusing to overwrite existing files to prevent accidental destruction of working code.

4. **`list_files`** -- Lists directory contents with glob pattern support (e.g., `**/*.py`), returning file paths relative to the project root for codebase navigation.

5. **`search_code`** -- Searches the codebase via regex pattern matching with file-type filtering (e.g., search only `.py` files), returning matching lines with file paths and line numbers.

6. **`run_command`** -- Executes a shell command with a configurable timeout (default 30 seconds), capturing stdout and stderr separately, used for running tests, linters, and build commands.

7. **`web_search`** -- Retrieves external documentation and resources from the web, used when the agent needs API references, library documentation, or error resolution guidance not available in the local codebase.

8. **`codebase_map`** -- Generates a tree-sitter-based repository map showing key symbols (functions, classes, methods) ranked by reference frequency (PageRank-inspired), giving the agent whole-project structural awareness without reading every file.
