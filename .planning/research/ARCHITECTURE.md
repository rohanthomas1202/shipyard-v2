# Architecture Research

**Domain:** Autonomous multi-agent coding system
**Researched:** 2026-03-27
**Confidence:** HIGH

## Standard Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Interface Layer                              │
│  ┌──────────────┐  ┌──────────────────────────────────────────┐    │
│  │  CLI Client   │  │  FastAPI Server (persistent loop)        │    │
│  │  (typer/httpx)│──│  POST /task, POST /continue, WS /stream  │    │
│  └──────────────┘  └──────────────┬───────────────────────────┘    │
├────────────────────────────────────┼────────────────────────────────┤
│                        Orchestration Layer                          │
│  ┌─────────────────────────────────┴──────────────────────────┐    │
│  │              LangGraph StateGraph (compiled)                │    │
│  │                                                             │    │
│  │  ┌──────────┐    ┌──────────┐    ┌──────────┐              │    │
│  │  │ Planner  │───>│  Coder   │───>│ Reviewer │              │    │
│  │  │ GPT-5.4  │    │GPT-5.3-C │    │ GPT-5.4  │              │    │
│  │  └──────────┘    └────┬─────┘    └────┬─────┘              │    │
│  │       │               │               │                     │    │
│  │       │          ┌────┴────┐     ┌────┴────┐               │    │
│  │       │          │  Tool   │     │ revise  │──> back to    │    │
│  │       │          │  Node   │     │ reject  │   Coder/Plan  │    │
│  │       │          └─────────┘     └─────────┘               │    │
│  └─────────────────────────────────────────────────────────────┘    │
│                                                                     │
│  ┌──────────────────────┐  ┌───────────────────────────────┐       │
│  │  Checkpointer        │  │  Context Manager               │       │
│  │  (SQLite/Postgres)   │  │  (summary compaction + inject) │       │
│  └──────────────────────┘  └───────────────────────────────┘       │
├─────────────────────────────────────────────────────────────────────┤
│                        Tool Layer                                    │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐             │
│  │read_file │ │edit_file │ │create_   │ │run_command│             │
│  │          │ │(anchor)  │ │file      │ │           │             │
│  └──────────┘ └──────────┘ └──────────┘ └───────────┘             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐             │
│  │list_files│ │search_   │ │codebase_ │ │web_search │             │
│  │          │ │code      │ │map       │ │           │             │
│  └──────────┘ └──────────┘ └──────────┘ └───────────┘             │
├─────────────────────────────────────────────────────────────────────┤
│                        Safety Layer                                  │
│  ┌──────────────────┐  ┌──────────────┐  ┌─────────────────┐      │
│  │ Syntax Validator  │  │ Git Rollback │  │ File Snapshots  │      │
│  │ (per-edit check)  │  │ (persistent) │  │ (in-memory)     │      │
│  └──────────────────┘  └──────────────┘  └─────────────────┘      │
├─────────────────────────────────────────────────────────────────────┤
│                        Observability Layer                           │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │              LangSmith Tracing (auto via LangGraph)         │   │
│  │  Every tool call, LLM invocation, state transition traced   │   │
│  └─────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | Responsibility | Typical Implementation |
|-----------|----------------|------------------------|
| CLI Client | Accept user input, display streamed output, manage sessions | Python `typer` CLI using `httpx` to talk to FastAPI |
| FastAPI Server | Persistent process; session management; holds compiled graph | FastAPI app with async lifespan managing checkpointer lifecycle |
| LangGraph StateGraph | Orchestrate agent transitions via conditional edges | `StateGraph(AgentState)` compiled with checkpointer |
| Planner Node | Analyze task, research codebase via read-only tools, produce step-by-step plan | GPT-5.4 with `codebase_map`, `read_file`, `search_code`, `list_files` bound |
| Coder Node | Execute plan steps via tools, perform surgical edits | GPT-5.3-Codex with full tool suite bound via `bind_tools` |
| Reviewer Node | Validate edits against plan, run tests, approve/revise/reject | GPT-5.4 with `read_file`, `run_command`, `search_code` bound |
| Tool Node | Execute tool calls dispatched by any agent | LangGraph `ToolNode(tools)` -- automatic dispatch based on tool_calls |
| Context Manager | Summarize old turns, inject external context, manage token budget | Custom pre-processing before agent invocations |
| Editing Engine | Anchor-based search/replace with 4-tier fallback chain | Pure Python module: exact -> whitespace -> indentation -> fuzzy |
| Checkpointer | Persist graph state at every node boundary per thread | `AsyncSqliteSaver` (dev) or `AsyncPostgresSaver` (prod) |
| Safety Layer | Validate syntax after edits, rollback on failure | Git auto-commits + in-memory snapshots + language-specific syntax checks |
| LangSmith | Trace every execution path for debugging and submission | Auto-instrumented by LangGraph; `LANGCHAIN_TRACING_V2=true` |

## Recommended Project Structure

```
shipyard/
├── cli/                        # CLI client (thin, talks to server)
│   ├── __init__.py
│   └── main.py                 # typer entrypoint, httpx/websocket client
├── server/                     # FastAPI persistent loop
│   ├── __init__.py
│   ├── app.py                  # FastAPI app, lifespan, routes
│   ├── routes.py               # /task, /continue/{thread_id}, /status
│   └── config.py               # Environment, model configs, constants
├── agents/                     # Agent node definitions (prompt + model + tools)
│   ├── __init__.py
│   ├── planner.py              # Planner: system prompt, GPT-5.4, read-only tools
│   ├── coder.py                # Coder: system prompt, GPT-5.3-Codex, full tools
│   └── reviewer.py             # Reviewer: system prompt, GPT-5.4, read + exec tools
├── graph/                      # LangGraph orchestration (how agents connect)
│   ├── __init__.py
│   ├── state.py                # AgentState TypedDict with Annotated reducers
│   ├── builder.py              # StateGraph construction, node wiring, compilation
│   └── routing.py              # Conditional edge functions (pure functions of state)
├── tools/                      # @tool definitions (flat, grouped by domain)
│   ├── __init__.py
│   ├── registry.py             # Central tool registry: all_tools, planner_tools, etc.
│   ├── file_tools.py           # read_file, edit_file, create_file, list_files
│   ├── search_tools.py         # search_code, web_search
│   ├── exec_tools.py           # run_command
│   └── map_tools.py            # codebase_map (tree-sitter repo map)
├── editing/                    # Anchor-based file editing engine (most critical module)
│   ├── __init__.py
│   ├── anchor.py               # Core search/replace logic
│   ├── fallback.py             # 4-tier chain: exact -> whitespace -> indent -> fuzzy
│   └── validation.py           # Per-language syntax checking after edits
├── context/                    # Context management (cross-cutting)
│   ├── __init__.py
│   ├── manager.py              # Summary compaction, token counting
│   ├── injection.py            # External context injection at runtime
│   └── codebase_map.py         # tree-sitter repo map generation + caching
├── safety/                     # Edit safety and rollback
│   ├── __init__.py
│   ├── git_ops.py              # Git checkpoint, rollback, branch management
│   └── snapshots.py            # In-memory file snapshot management
└── tests/
    ├── unit/                   # Unit tests per module
    │   ├── test_editing/       # Thorough tests for fallback chain
    │   ├── test_tools/
    │   └── test_routing/
    ├── integration/            # End-to-end agent flow tests
    └── ship_rebuild/           # Ship app rebuild test harness + docs
```

### Structure Rationale

- **`agents/` separate from `graph/`:** Agents define *what* each node does (prompt, model selection, tool binding). Graph defines *how* nodes connect (edges, conditions, compilation). Change agent behavior without touching orchestration, and vice versa.
- **`tools/registry.py`:** Central module that exports tool subsets per agent role (`planner_tools`, `coder_tools`, `reviewer_tools`). Prevents the anti-pattern of binding all tools to all agents.
- **`editing/` isolated:** The anchor-based editing engine is the most scrutinized requirement. It must be testable completely independently of agents, LLMs, or LangGraph. Pure functions in, pure results out.
- **`context/` cross-cutting:** Both Planner and Coder consume context, but neither should own compaction or injection logic. Separate module serves both.
- **`safety/` system-wide:** Rollback and validation serve the entire system. A failed `run_command` or `create_file` might also need safety handling, not just `edit_file`.

## Architectural Patterns

### Pattern 1: Shared-State Sequential Pipeline with Review Loop

**What:** All agents communicate through a single shared `AgentState` TypedDict. The graph flows Planner -> Coder -> Reviewer linearly, with conditional edges creating a revision loop (Reviewer -> Coder) and a re-plan escape hatch (Reviewer -> Planner).

**When to use:** This is the core orchestration pattern for the entire system. Use it because the agents need full visibility into prior work -- the Coder needs the plan, and the Reviewer needs both the plan and the edits.

**Trade-offs:** Simple to reason about and debug (one state object, visible everywhere). LangSmith traces show the full state at every transition. Downside: state can grow large without compaction. Mitigate with the Context Manager.

**Evidence:** This matches both Open SWE (Manager -> Planner -> Programmer+Reviewer) and Qodo's coding agent (Context Collector -> Planner -> Executor -> Validator). Both use LangGraph's shared state with conditional loopback.

**Example:**

```python
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    """Central state schema. Every field is the contract between agents."""

    # === Conversation (accumulates via reducer) ===
    messages: Annotated[list, add_messages]

    # === Task definition (set once at input) ===
    task: str                          # Original user instruction
    injected_context: list[str]        # External specs, schemas, test results

    # === Planner output (written by Planner, read by Coder + Reviewer) ===
    plan: list[dict]                   # Step-by-step plan: [{step, description, files}]
    current_step: int                  # Which step Coder is executing

    # === Coder output (written by Coder, read by Reviewer) ===
    files_in_context: list[str]        # Files currently loaded/relevant
    edits_made: list[dict]             # Record: [{file, search, replace, tier, success}]
    file_snapshots: dict[str, str]     # Pre-edit snapshots: {filepath: content}

    # === Reviewer output (written by Reviewer, read by routing) ===
    review_result: str                 # "approve" | "revise" | "reject"
    review_feedback: str               # Specific feedback for Coder on revisions

    # === Control flow ===
    revision_count: int                # How many Reviewer->Coder cycles
    current_agent: str                 # "planner" | "coder" | "reviewer"
    iteration_count: int               # Total tool-call iterations (safety limit)
    max_iterations: int                # Configurable cap (default: 50)

    # === Context management ===
    codebase_map: str                  # tree-sitter generated repo map
    summary: str                       # Compacted history of older turns

    # === Error handling ===
    error: str | None                  # Current error state
    should_rollback: bool              # Trigger rollback on next edit failure


# === Graph construction ===
graph = StateGraph(AgentState)

graph.add_node("planner", planner_node)
graph.add_node("coder", coder_node)
graph.add_node("coder_tools", ToolNode(coder_tools))
graph.add_node("reviewer", reviewer_node)
graph.add_node("reviewer_tools", ToolNode(reviewer_tools))

graph.add_edge(START, "planner")
graph.add_edge("planner", "coder")
graph.add_conditional_edges("coder", route_after_coder, {
    "tools": "coder_tools",
    "review": "reviewer",
})
graph.add_edge("coder_tools", "coder")       # Tool results -> back to Coder
graph.add_conditional_edges("reviewer", route_after_review, {
    "tools": "reviewer_tools",
    "approve": END,
    "revise": "coder",
    "reject": "planner",
})
graph.add_edge("reviewer_tools", "reviewer")  # Tool results -> back to Reviewer
```

### Pattern 2: Agent-as-Node with Role-Scoped Tool Binding

**What:** Each agent is a node function that binds a specific LLM model to a specific subset of tools. The agent's system prompt defines its role and constraints. Tool execution is handled by dedicated `ToolNode` instances.

**When to use:** Always. This is the standard LangGraph pattern. Different agents get different capabilities.

**Trade-offs:** Clean separation of identity (prompt + model) from execution (tools). Easy to test each agent in isolation. The cost is managing separate tool registries, but `tools/registry.py` centralizes this.

**Example:**

```python
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import ToolNode
from tools.registry import planner_tools, coder_tools, reviewer_tools

# Different models for different roles
planner_llm = ChatOpenAI(model="gpt-5.4", temperature=0).bind_tools(planner_tools)
coder_llm = ChatOpenAI(model="gpt-5.3-codex", temperature=0).bind_tools(coder_tools)
reviewer_llm = ChatOpenAI(model="gpt-5.4", temperature=0).bind_tools(reviewer_tools)

# Tool subsets per role:
# planner_tools  = [read_file, list_files, search_code, codebase_map]     (read-only)
# coder_tools    = [read_file, edit_file, create_file, list_files,
#                   search_code, run_command, codebase_map]                (full suite)
# reviewer_tools = [read_file, run_command, search_code]                  (read + test)
```

### Pattern 3: Conditional Routing via Pure State Functions

**What:** Edge routing functions are pure functions that inspect state fields and return a string indicating the next node. This is how LangGraph implements dynamic control flow.

**When to use:** After every agent node. The routing function decides: does the agent need more tool calls? Is it time to hand off to the next agent? Has an error occurred?

**Trade-offs:** Explicit, testable, and visible in traces. Keep all routing logic in one module (`graph/routing.py`) to prevent scattered conditionals.

**Example:**

```python
def route_after_coder(state: AgentState) -> str:
    """Route after Coder: to tools, or to Reviewer."""
    last_message = state["messages"][-1]

    # If the LLM returned tool calls, execute them
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"

    # Safety: iteration limit reached
    if state["iteration_count"] >= state["max_iterations"]:
        return "review"

    # Otherwise, Coder is done -> send to Reviewer
    return "review"


def route_after_review(state: AgentState) -> str:
    """Route after Reviewer: approve, revise, or reject."""
    last_message = state["messages"][-1]

    # Reviewer may also need tools (read_file, run_command for tests)
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"

    if state["review_result"] == "approve":
        return "approve"

    # Prevent infinite revision loops
    if state["revision_count"] >= 3:
        return "approve"  # Force-approve with warning

    if state["review_result"] == "reject":
        return "reject"   # Major re-plan needed

    return "revise"        # Feedback -> back to Coder
```

### Pattern 4: Checkpointer-Based Persistent Loop via FastAPI

**What:** The LangGraph graph is compiled with a checkpointer during FastAPI's lifespan. Each user session gets a `thread_id`. State is automatically persisted at every node boundary, enabling the persistent loop pattern: accept instruction, execute, wait for next instruction, resume.

**When to use:** Always. This is the integration point between the persistent CLI loop and the LangGraph state machine. The `thread_id` is the session identifier that connects sequential user interactions.

**Trade-offs:** `MemorySaver` for fast iteration in dev (state lost on restart). `AsyncSqliteSaver` for dev with persistence. `AsyncPostgresSaver` for Railway deployment. The overhead of checkpointing is minimal -- LangGraph does it automatically.

**Example:**

```python
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.types import Command
from contextlib import asynccontextmanager
from fastapi import FastAPI
from uuid import uuid4

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Dev: SQLite. Prod: Postgres via DATABASE_URL env var.
    async with AsyncSqliteSaver.from_conn_string("checkpoints.db") as checkpointer:
        await checkpointer.setup()
        app.state.graph = build_graph().compile(checkpointer=checkpointer)
        yield

app = FastAPI(lifespan=lifespan)

@app.post("/task")
async def submit_task(request: TaskRequest):
    """Start a new task. Returns thread_id for continuation."""
    thread_id = str(uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    result = await app.state.graph.ainvoke(
        {"task": request.instruction, "messages": [], "injected_context": request.context or []},
        config=config,
    )
    return {"thread_id": thread_id, "result": format_result(result)}

@app.post("/continue/{thread_id}")
async def continue_task(thread_id: str, request: ContinueRequest):
    """Continue an existing session with new instruction or feedback."""
    config = {"configurable": {"thread_id": thread_id}}
    result = await app.state.graph.ainvoke(
        Command(resume=request.message),
        config=config,
    )
    return {"result": format_result(result)}
```

### Pattern 5: Edit Fallback Chain (Anchor-Based)

**What:** Multi-tier matching for search/replace blocks, inspired by Aider's proven approach. Each tier is progressively more lenient.

**When to use:** Every `edit_file` tool call. This is the most critical pattern in the system.

**Trade-offs:** Exact match is always preferred (zero ambiguity). Each fallback tier adds risk of incorrect match. Fuzzy matching (tier 4) should be logged prominently in traces. The tier used is recorded in `edits_made` for the Reviewer to inspect.

```python
def apply_edit(content: str, search: str, replace: str) -> tuple[str, str]:
    """Apply search/replace with 4-tier fallback. Returns (new_content, match_tier)."""

    # Tier 1: Exact match -- zero ambiguity
    if search in content:
        return content.replace(search, replace, 1), "exact"

    # Tier 2: Whitespace-insensitive -- handles trailing spaces, line endings
    if match := find_whitespace_insensitive(content, search):
        return apply_at_position(content, match, replace), "whitespace"

    # Tier 3: Indentation-preserving -- handles indent mismatches
    if match := find_indent_flexible(content, search):
        return apply_preserving_indent(content, match, replace), "indentation"

    # Tier 4: Fuzzy match (rapidfuzz, threshold 0.7) -- last resort
    if match := fuzzy_find(content, search, threshold=0.7):
        return apply_at_position(content, match, replace), "fuzzy"

    raise EditError(f"No match found across all 4 tiers")
```

## Data Flow

### Primary Request Flow

```
User sends instruction via CLI
    |
    v
CLI -> POST /task to FastAPI (or WS /stream for streaming)
    |
    v
FastAPI creates thread_id, invokes graph.ainvoke() with initial state
    |
    v
LangGraph enters compiled StateGraph at START
    |
    v
┌─── PLANNER (GPT-5.4) ───────────────────────────────────┐
│  Inputs from state: task, codebase_map, injected_context  │
│  Actions:                                                  │
│    1. Read codebase_map for whole-repo awareness           │
│    2. Use read_file/search_code to understand relevant code│
│    3. Produce plan: [{step, description, target_files}]    │
│  Writes to state: plan, current_step=0, files_in_context   │
│  Route: always -> Coder                                    │
└────────────────────────────────────────────┬───────────────┘
                                             |
                                             v
┌─── CODER (GPT-5.3-Codex) ───────────────────────────────┐
│  Inputs from state: plan, current_step, review_feedback   │
│  Actions (looping with ToolNode):                         │
│    1. Read plan step from state                           │
│    2. Call tools: edit_file, create_file, run_command      │
│    3. Each edit: anchor match -> syntax validate -> snapshot│
│    4. On tool_calls: route to ToolNode, results return     │
│    5. Repeat until plan steps complete                     │
│  Writes to state: edits_made, file_snapshots, current_step │
│  Route: tool_calls -> ToolNode -> Coder | done -> Reviewer │
└────────────────────────────────────────────┬───────────────┘
                                             |
                                             v
┌─── REVIEWER (GPT-5.4) ──────────────────────────────────┐
│  Inputs from state: plan, edits_made, files_in_context    │
│  Actions:                                                  │
│    1. Read plan + edits_made to verify plan compliance     │
│    2. Use read_file to inspect actual file state           │
│    3. Use run_command to execute tests if applicable       │
│    4. Decide: approve / revise / reject                    │
│  Writes to state: review_result, review_feedback           │
│  Route:                                                    │
│    approve -> END (success)                                │
│    revise  -> Coder (with feedback, revision_count++)      │
│    reject  -> Planner (fundamental re-plan needed)         │
└────────────────────────────────────────────┬───────────────┘
                                             |
                                             v
Result returned via API -> CLI displays to user
State checkpointed -> ready for next instruction on same thread
```

### Tool Execution Cycle (within any agent)

```
Agent LLM generates response
    |
    ├── Response has tool_calls?
    │   YES:
    │   |
    │   v
    │   route_after_X() returns "tools"
    │   |
    │   v
    │   ToolNode dispatches to @tool function by name
    │   |
    │   ├── edit_file: anchor engine -> syntax check -> snapshot
    │   ├── read_file: direct file read, add to files_in_context
    │   ├── run_command: subprocess execution, capture output
    │   └── etc.
    │   |
    │   v
    │   Tool result appended to state.messages (via add_messages reducer)
    │   |
    │   v
    │   Edge routes back to the same agent node
    │   Agent reads tool result, decides next action
    │
    └── No tool_calls:
        Agent is done -> route to next agent or END
```

### Context Compaction Flow

```
Before each agent invocation (pre-processing step):
    |
    v
Estimate token count of state.messages
    |
    ├── Under threshold (e.g., 80% of context window):
    │   Pass messages as-is
    │
    └── Over threshold:
        |
        v
        Partition messages: [old_messages | recent_N_messages]
        |
        v
        Summarize old_messages into compact summary via LLM
        |
        v
        Replace old_messages with single SystemMessage(summary)
        |
        v
        Keep recent_N_messages verbatim (preserves tool call/result pairs)
        |
        v
        Update state.summary with new compacted summary
```

### Key Data Flows

1. **Task -> Plan:** User instruction enters as `state.task`. Planner produces `state.plan` (list of structured steps). Plan is written once and read by both Coder and Reviewer. Neither modifies it (Reviewer can only reject back to Planner for a new plan).

2. **Plan -> Edits:** Coder iterates `state.plan[state.current_step]`, executing each step via tool calls. Each edit is recorded in `state.edits_made` with full metadata (file, search block, replace block, match tier, success boolean). Pre-edit file content is stored in `state.file_snapshots` for rollback.

3. **Edits -> Review:** Reviewer reads `state.plan` and `state.edits_made` to verify the Coder followed the plan. It also uses `read_file` to inspect actual on-disk state and `run_command` to execute tests. The review result and feedback are written to state.

4. **Review -> Revision Loop:** If `state.review_result == "revise"`, the conditional edge routes back to Coder. Coder reads `state.review_feedback` to understand what to fix. `state.revision_count` increments. After 3 revisions, auto-approve with a warning.

5. **Context Injection:** External context (specs, schemas, test results, previous outputs) enters via `state.injected_context` at task submission. Available to all agents. Does not change during execution.

6. **Session Continuity:** When the user sends a follow-up instruction to the same `thread_id`, the checkpointer restores the full state from the previous invocation. The new instruction enters as a new `HumanMessage` appended to `state.messages`. The graph re-enters at START and the Planner has full history.

## Scaling Considerations

| Scale | Architecture Adjustments |
|-------|--------------------------|
| Single user (MVP target) | In-process FastAPI + SQLite checkpointer. Simple and sufficient. |
| 5-10 concurrent users | `AsyncPostgresSaver` for checkpointing. Async graph invocation. Task queue for long operations. |
| 100+ concurrent users | LangGraph Platform (cloud hosted). Worker pool. Separate API from compute. Per-user token budgets. |

### Scaling Priorities

1. **First bottleneck: LLM latency.** Each agent call takes 5-30 seconds. The persistent loop hides this from the user (they wait naturally), but concurrent users would queue. Solution: async invocation with `/status` polling endpoint and WebSocket streaming.
2. **Second bottleneck: File system contention.** Multiple concurrent tasks editing the same repository will conflict. Solution: per-task git branch isolation. Not needed for the single-user target.

## Anti-Patterns

### Anti-Pattern 1: Full-File Rewrite Instead of Surgical Edit

**What people do:** Have the Coder LLM output entire file contents and replace files wholesale.
**Why it's wrong:** Breaks surrounding code the LLM did not intend to change. Wastes tokens. Fails on large files exceeding context. This is the single most scrutinized requirement for this project.
**Do this instead:** Anchor-based search/replace with the 4-tier fallback chain. The LLM outputs only the changed lines plus anchoring context.

### Anti-Pattern 2: All Tools Bound to All Agents

**What people do:** Bind the full tool suite to every agent for convenience.
**Why it's wrong:** The Planner should never edit files -- it researches and plans. The Reviewer should not create files -- it validates. Giving agents tools they should not use wastes prompt space and increases risk of unintended actions.
**Do this instead:** Role-scoped tool binding via `tools/registry.py`. Planner: read-only. Coder: full suite. Reviewer: read + execute.

### Anti-Pattern 3: No Revision Limit on Review Loop

**What people do:** Let Reviewer send work back to Coder indefinitely.
**Why it's wrong:** Creates infinite loops. The Coder and Reviewer may disagree on approach, leading to oscillating revisions that burn tokens.
**Do this instead:** Cap revision cycles at 3 (configurable via `max_revisions` in state or config). After the cap, auto-approve with a warning, or surface to the user.

### Anti-Pattern 4: Monolithic Agent State with No Compaction

**What people do:** Append every message, tool call, and tool result to `state.messages` without summarization.
**Why it's wrong:** Context window fills rapidly. A single Coder iteration with 10 tool calls generates 20+ messages (call + result). A 5-step plan with 2 revisions could produce 200+ messages, each potentially containing file contents.
**Do this instead:** Context compaction: summarize older turns, keep recent verbatim, prune verbose tool outputs after processing. With GPT-5.4's 1M context window this is less urgent, but still necessary for cost control and response quality.

### Anti-Pattern 5: Stateless FastAPI Endpoints

**What people do:** Reconstruct state from scratch on every request (no checkpointer).
**Why it's wrong:** Loses conversation context. Cannot resume interrupted operations. Wastes tokens re-sending full history.
**Do this instead:** LangGraph checkpointer with `thread_id`. State persists automatically at every node boundary. Resume from any checkpoint with zero reconstruction.

### Anti-Pattern 6: Skipping Syntax Validation After Edits

**What people do:** Trust LLM output and proceed without validation.
**Why it's wrong:** Anchor-based edits can produce syntax errors if the match is slightly off (especially at fuzzy tier). The Coder cannot self-correct without feedback.
**Do this instead:** Run syntax checks immediately after every edit (`compile()` for Python, language-specific linters for others). On failure: rollback the edit, feed the error back to Coder. Record failures in `edits_made`.

## Integration Points

### External Services

| Service | Integration Pattern | Notes |
|---------|---------------------|-------|
| OpenAI API (GPT-5.4) | `ChatOpenAI(model="gpt-5.4")` from `langchain_openai` | Used for Planner and Reviewer. 1M context window. Temperature 0. |
| OpenAI API (GPT-5.3-Codex) | `ChatOpenAI(model="gpt-5.3-codex")` from `langchain_openai` | Used for Coder. Purpose-built for agentic coding. Temperature 0. |
| LangSmith | Auto-traced via LangGraph runtime | Set `LANGCHAIN_TRACING_V2=true`, `LANGCHAIN_API_KEY`, `LANGCHAIN_PROJECT`. Every node, tool, and LLM call traced automatically. Share trace links for submission. |
| Git (target repository) | `subprocess` via `run_command` tool + `safety/git_ops.py` | Auto-commit before edits for rollback. Agent operates on dedicated branch. |
| tree-sitter | Python `tree_sitter` bindings | Generates codebase map (Aider-inspired). Run once at task start, cache in state. |
| Railway (deployment) | Dockerfile + `railway.toml` | FastAPI server deployed as persistent service. PostgreSQL add-on for checkpointer. |

### Internal Boundaries

| Boundary | Communication | Notes |
|----------|---------------|-------|
| CLI <-> FastAPI | HTTP REST + WebSocket (for streaming) | CLI is a thin client. All logic server-side. CLI only formats output. |
| FastAPI <-> LangGraph | Direct Python (`graph.ainvoke()` / `graph.astream_events()`) | Same process. FastAPI manages the compiled graph via `app.state`. |
| Agent nodes <-> ToolNode | LangGraph message protocol (`tool_calls` in AIMessage) | Agent returns tool_calls, ToolNode dispatches, results flow back via `add_messages`. |
| `edit_file` tool <-> Editing engine | Direct Python function call | Tool function calls `editing/anchor.py` for matching, `editing/validation.py` for syntax check. |
| Editing engine <-> Safety layer | Direct Python function call | Before edit: `snapshots.save()`. After edit: `validation.check()`. On failure: `git_ops.rollback()`. |
| Graph <-> Checkpointer | Automatic via LangGraph compilation | State saved at every node boundary. Thread-based isolation. Zero code in agent nodes. |

## Build Order (Dependency-Driven)

The architecture has clear dependency layers dictating build order:

```
Phase 1: Foundation (no inter-dependencies)
  ├── graph/state.py          -- State schema is the contract everything agrees on
  ├── editing/*               -- Core editing engine, testable in isolation
  ├── safety/*                -- Git ops + snapshots, testable in isolation
  └── tools/*                 -- @tool functions, depend on editing + safety

Phase 2: Agent Nodes (depend on Phase 1)
  ├── agents/planner.py       -- Needs tools + state schema
  ├── agents/coder.py         -- Needs tools + state schema
  ├── agents/reviewer.py      -- Needs tools + state schema
  ├── graph/routing.py        -- Pure functions of state schema
  └── graph/builder.py        -- Wires agents + routing into StateGraph

Phase 3: Persistence + Server (depend on Phase 2)
  ├── server/app.py           -- Compiles graph with checkpointer
  ├── server/routes.py        -- Exposes graph via HTTP/WS
  └── cli/main.py             -- Thin client for server API

Phase 4: Intelligence Layer (depend on Phase 3 working e2e)
  ├── context/manager.py      -- Summary compaction (optimize after basic flow works)
  ├── context/codebase_map.py -- tree-sitter repo map (enhances Planner quality)
  └── LangSmith verification  -- Verify traces after full flow exists

Phase 5: Integration Test
  └── Ship app rebuild        -- Exercises entire system end-to-end
```

**Rationale:** Build inside-out. The state schema is the contract -- define it first and never change it lightly. The editing engine and tools are pure functions with no LLM dependency, so they can be built and tested with deterministic inputs. Agents come next as LLM + tools + prompt. The graph wires agents together. The server wraps the graph. The CLI wraps the server. Each layer depends only on the one below it. Context management and codebase mapping are enhancements that improve quality but are not required for the basic flow to work.

## Sources

- [LangGraph Multi-Agent Workflows (LangChain Blog)](https://blog.langchain.com/langgraph-multi-agent-workflows/) - Multi-agent orchestration patterns, shared state communication
- [Open SWE: Asynchronous Coding Agent (LangChain Blog)](https://blog.langchain.com/introducing-open-swe-an-open-source-asynchronous-coding-agent/) - Manager/Planner/Programmer+Reviewer architecture, LangGraph Platform deployment
- [Why Qodo Chose LangGraph (Qodo Blog)](https://www.qodo.ai/blog/why-we-chose-langgraph-to-build-our-coding-agent/) - Context Collector -> Planner -> Executor -> Validator pattern, PostgreSQL checkpointing
- [Mastering LangGraph State Management (SparkCo)](https://sparkco.ai/blog/mastering-langgraph-state-management-in-2025) - Annotated reducers, add_messages, operator.add patterns
- [LangGraph: Build Stateful AI Agents (Real Python)](https://realpython.com/langgraph-python/) - StateGraph construction, bind_tools, conditional edges, graph compilation
- [LangGraph HITL with FastAPI (Medium)](https://shaveen12.medium.com/langgraph-human-in-the-loop-hitl-deployment-with-fastapi-be4a9efcd8c0) - Checkpointer + FastAPI lifespan integration, Command(resume=) pattern
- [LangGraph Persistence Guide (Fast.io)](https://fast.io/resources/langgraph-persistence/) - Thread-based checkpointing, MemorySaver vs PostgresSaver vs SQLiteSaver
- [Production Multi-Agent Communication (MarkTechPost)](https://www.marktechpost.com/2026/03/01/how-to-design-a-production-grade-multi-agent-communication-system-using-langgraph-structured-message-bus-acp-logging-and-persistent-shared-state-architecture/) - Structured message bus, shared state architecture patterns
- [Build Your Own AI Coding Agent with LangGraph (Medium)](https://medium.com/@mariumaslam499/build-your-own-ai-coding-agent-with-langgraph-040644343e73) - State schema examples, graph compilation patterns
- [Coding Agent with Modal Sandboxes and LangGraph (Modal Docs)](https://modal.com/docs/examples/agent) - Generate->Execute->Evaluate cycle pattern
- [LangGraph Persistence (LangChain Docs)](https://docs.langchain.com/oss/python/langgraph/persistence) - Official checkpointer documentation

---
*Architecture research for: Shipyard - Autonomous Multi-Agent Coding System*
*Researched: 2026-03-27*
