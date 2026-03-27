# Phase 1: Project Foundation + Pre-Research - Research

**Researched:** 2026-03-27
**Domain:** Python project scaffolding, pyproject.toml packaging, open-source coding agent research
**Confidence:** HIGH

## Summary

Phase 1 is a greenfield scaffolding and research-document phase. No agent code is written. The deliverables are: (1) a working Python package with all core dependencies importable via `pip install -e .`, (2) a 5-layer directory structure with placeholder modules, (3) a PRESEARCH.md that follows the Shipyard.pdf Pre-Search Checklist (13 questions across 3 phases), and (4) a GitHub repository with README containing setup guide and architecture overview.

The critical discovery from environment probing is that neither `uv` nor Python 3.12 are installed on this machine. The system has Python 3.14.3. The CONTEXT.md decision D-12 locks `uv` as the package manager, so it must be installed first. Python 3.14 should work with the locked dependencies but requires verification since CLAUDE.md specifies 3.12 as the "stable sweet spot." The planner must address this gap.

**Primary recommendation:** Install `uv` first, use it to manage a Python 3.12 virtual environment (`uv python install 3.12`), scaffold the flat-layout package, verify all imports, then write PRESEARCH.md following the exact 13-question checklist from Shipyard.pdf Appendix.

<user_constraints>

## User Constraints (from CONTEXT.md)

### Locked Decisions
- **D-01:** Cover three agents: Aider, SWE-Agent, and OpenCode. No additional agents needed.
- **D-02:** Focused extraction style -- 2-3 paragraphs per agent focused on what Shipyard borrows (Aider's edit format, SWE-Agent's tool design, OpenCode's context management). Skip irrelevant features.
- **D-03:** Architecture narrative emphasizes decision justifications -- why each approach was chosen (anchor-based editing, LangGraph, tiered models), with alternatives considered and trade-offs weighed.
- **D-04:** Reference Shipyard.pdf directly -- cite specific requirements where decisions align. Shows research informed real constraints.
- **D-05:** Flat package layout: `shipyard/` with subpackages for each layer -- `interface/`, `orchestration/`, `tools/`, `safety/`, `observability/`, `core/`. One level deep.
- **D-06:** Placeholder modules contain a docstring explaining purpose + `pass`. Minimal but importable.
- **D-07:** `tests/` directory mirrors `shipyard/` structure with empty test files. pytest configured in pyproject.toml.
- **D-08:** Package name is `shipyard`. Import as `import shipyard`.
- **D-09:** README contains: project description, setup guide (clone/install/run), architecture overview with 5-layer diagram, and tech stack table. Satisfies DLVR-06.
- **D-10:** Single `main` branch -- commit directly. Branch only for experiments if needed.
- **D-11:** No CI/CD in Phase 1. Add GitHub Actions (pytest + ruff) when there's actual code to validate (Phase 2+).
- **D-12:** Use `pyproject.toml` with `uv` as package manager. `uv.lock` for reproducible installs.
- **D-13:** Version pinning: minimum bounds (`>=`) -- e.g., `langgraph>=1.1.0`. uv.lock handles exact reproducibility.
- **D-14:** Dev dependencies in `[project.optional-dependencies.dev]` -- pytest, ruff, pytest-asyncio. Install with `pip install -e .[dev]` or `uv pip install -e .[dev]`.

### Claude's Discretion
- Exact file names within subpackages (e.g., whether `tools/` has one file per tool or grouped files)
- `.gitignore` contents and `.env.example` template
- pyproject.toml metadata fields (author, license, classifiers)

### Deferred Ideas (OUT OF SCOPE)
None -- discussion stayed within phase scope

</user_constraints>

<phase_requirements>

## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| DLVR-01 | PRESEARCH.md: open source research (2+ agents studied), file editing strategy choice + justification, architecture design | Shipyard.pdf Appendix defines exact 13-question checklist. Research on Aider, SWE-Agent, OpenCode provides content. |
| DLVR-06 | GitHub repository: setup guide, architecture overview, clone-and-run ready | pyproject.toml patterns, flat layout structure, README content requirements documented below. |

</phase_requirements>

## Standard Stack

### Core (Phase 1 only -- dependencies to install, not implement)

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| langgraph | >=1.1.0 | Agent orchestration | Locked per CLAUDE.md |
| langchain-openai | >=1.1.11 | OpenAI integration for LangGraph | Locked per CLAUDE.md |
| openai | >=2.30.0 | Direct OpenAI API access | Locked per CLAUDE.md |
| fastapi[standard] | >=0.135.2 | HTTP server (includes uvicorn) | Locked per CLAUDE.md |
| pydantic | >=2.12.5 | Data validation | Locked per CLAUDE.md |
| langsmith | >=0.7.22 | Tracing | Locked per CLAUDE.md |
| tree-sitter | >=0.25.2 | AST parsing | Locked per CLAUDE.md |
| tree-sitter-language-pack | >=0.4.0 | Language grammars | Locked per CLAUDE.md |
| rapidfuzz | >=3.14.3 | Fuzzy matching | Locked per CLAUDE.md |
| gitpython | >=3.1.46 | Git operations | Locked per CLAUDE.md |
| python-dotenv | >=1.0.0 | Env var management | Locked per CLAUDE.md |
| langgraph-checkpoint-sqlite | >=2.0.0 | Dev checkpointing | Locked per CLAUDE.md |
| httpx | >=0.27.0 | HTTP client | Locked per CLAUDE.md |

### Dev Dependencies

| Library | Purpose |
|---------|---------|
| pytest | Testing |
| pytest-asyncio | Async test support |
| ruff | Linting + formatting |

### Tooling

| Tool | Version | Purpose |
|------|---------|---------|
| uv | latest | Package manager (D-12) |
| Python | 3.12 | Runtime (CLAUDE.md specifies 3.12) |

**Installation sequence:**
```bash
# Install uv (if not present)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create project with Python 3.12
uv python install 3.12
uv init --python 3.12
# Then manually configure pyproject.toml

# Install in editable mode
uv pip install -e ".[dev]"
```

## Architecture Patterns

### Recommended Project Structure (D-05, D-07)

```
shipyard/                    # Root -- flat layout (D-05)
  shipyard/                  # Package directory
    __init__.py              # Package root, version string
    core/                    # Shared types, config, state schema
      __init__.py
    interface/               # CLI + FastAPI server (Layer 1)
      __init__.py
    orchestration/           # LangGraph state machine, agent nodes (Layer 2)
      __init__.py
    tools/                   # Tool implementations (Layer 3)
      __init__.py
    safety/                  # Edit validation, rollback, syntax checks (Layer 4)
      __init__.py
    observability/           # LangSmith integration, tracing helpers (Layer 5)
      __init__.py
  tests/                     # Mirrors shipyard/ (D-07)
    __init__.py
    test_core/
      __init__.py
    test_interface/
      __init__.py
    test_orchestration/
      __init__.py
    test_tools/
      __init__.py
    test_safety/
      __init__.py
    test_observability/
      __init__.py
  pyproject.toml             # Package config (D-12, D-13, D-14)
  uv.lock                    # Reproducible installs
  .env.example               # Template for API keys
  .gitignore                 # Python + env exclusions
  README.md                  # Setup guide + architecture (D-09)
  PRESEARCH.md               # Pre-search deliverable (DLVR-01)
```

### Pattern: Flat Layout with pyproject.toml

**What:** Package source lives at top level (`shipyard/` not `src/shipyard/`), configured entirely in pyproject.toml.

**Why:** D-05 locks flat layout. For a single-package project like Shipyard, flat layout is simpler and `pip install -e .` works identically. The `uv` tool defaults to flat layout.

**pyproject.toml structure:**
```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "shipyard"
version = "0.1.0"
description = "An autonomous coding agent that makes surgical file edits"
readme = "README.md"
requires-python = ">=3.12"
dependencies = [
    "langgraph>=1.1.0",
    "langchain-openai>=1.1.11",
    "openai>=2.30.0",
    "fastapi[standard]>=0.135.2",
    "pydantic>=2.12.5",
    "langsmith>=0.7.22",
    "tree-sitter>=0.25.2",
    "tree-sitter-language-pack>=0.4.0",
    "rapidfuzz>=3.14.3",
    "gitpython>=3.1.46",
    "python-dotenv>=1.0.0",
    "langgraph-checkpoint-sqlite>=2.0.0",
    "httpx>=0.27.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.24.0",
    "ruff>=0.8.0",
]

[project.scripts]
shipyard = "shipyard.interface.cli:main"

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"

[tool.ruff]
target-version = "py312"
line-length = 88
```

### Pattern: Placeholder Modules (D-06)

**What:** Each `__init__.py` contains a docstring explaining the subpackage's purpose + `pass`.

**Example:**
```python
"""Shipyard Tools Layer.

Implements the agent's tool system: read_file, edit_file, create_file,
list_files, search_code, run_command, web_search, codebase_map.
Tools are registered as LangGraph ToolNodes for agent consumption.
"""
```

### Anti-Patterns to Avoid
- **Over-scaffolding:** Do not create individual tool files yet (e.g., `tools/read_file.py`). Phase 1 creates subpackage-level placeholders only. Individual modules come in implementation phases.
- **src layout:** D-05 locks flat layout. Do not use `src/shipyard/`.
- **setup.py:** Use pyproject.toml exclusively. setup.py is legacy.
- **requirements.txt:** Use pyproject.toml dependencies + uv.lock. No separate requirements files.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Package management | Custom install scripts | `uv` + pyproject.toml | Handles venvs, installs, locking, Python version management |
| Python version management | pyenv + manual config | `uv python install 3.12` | uv manages Python versions natively since v0.3+ |
| .gitignore | Write from scratch | GitHub's Python template | Covers __pycache__, .env, .venv, dist/, *.egg-info, .mypy_cache |
| Build backend | setuptools config | hatchling | Modern, minimal config, works with flat layout out of the box |

## PRESEARCH.md Content Research

### Shipyard.pdf Pre-Search Checklist (Exact Template)

The PRESEARCH.md must follow the 13-question checklist from the Shipyard.pdf appendix. This is the submission format -- not a free-form document.

**Phase 1: Open Source Research (Questions 1-2)**

1. For each agent studied (Aider, SWE-Agent, OpenCode):
   - Which agent, and which parts of the source code you read
   - How it handles file editing -- mechanism, tradeoffs, failure modes
   - How it manages context across turns
   - How it handles failed tool calls and unexpected output
   - What you would take from it
   - What you would do differently, and why

2. Which file editing strategy are you adopting and why? What are its failure modes and how will you handle them?

**Phase 2: Architecture Design (Questions 3-8)**

3. System diagram -- full flow from user instruction through agent loop to output, including at least one error branch (Mermaid or image)
4. File editing strategy -- describe the mechanism step by step. What does the agent do when it gets the location wrong?
5. Multi-agent design -- orchestration model, how agents communicate, how outputs are merged
6. Context injection spec -- what types of context, in what format, at what point in the loop
7. Context injection spec (duplicate in PDF -- address both angles)
8. Any additional tools your agent will need -- list them with a one-sentence description of each

**Phase 3: Stack and Operations (Questions 9-13)**

9. What framework are you using for the agent loop and multi-agent coordination, and why?
10. Where does your persistent loop run? How is it kept alive between instructions?
11. What is your token budget per invocation? Where are the cost cliffs?
12. What does your agent do when it makes a bad edit? How does it detect and recover?
13. What gets logged? Describe what a complete run trace looks like for a typical edit.

### Open-Source Agent Research Content

#### Aider -- File Editing (Confidence: HIGH)

**What Shipyard borrows:** The search/replace edit format with fallback matching chain.

Aider supports 6 edit formats: whole, diff (search/replace blocks), diff-fenced, udiff, editor-diff, editor-whole. The `diff` format uses SEARCH/REPLACE blocks with git merge conflict-style markers:

```
<<<<<<< SEARCH
[original content to find]
=======
[replacement content]
>>>>>>> REPLACE
```

Key lessons from Aider:
- **Format choice matters enormously:** Switching GPT-4 Turbo from whole to diff format raised success from 26% to 59%.
- **LLMs disobey format instructions:** Most edit errors happen because the LLM produces output in the wrong format. Robust parsing is essential.
- **Repo map via tree-sitter + PageRank:** Aider builds a repository map showing key symbols ranked by importance. This gives the LLM whole-repo awareness without consuming entire files.
- **Git-first approach:** Auto-commits before every edit for rollback. Each edit cycle is atomic.
- **Architect/Editor pattern:** Two-model approach where a reasoning model plans and a coding model edits -- directly maps to Shipyard's Planner/Coder pattern.

**What Shipyard does differently:** Aider's fallback chain (exact -> whitespace-insensitive -> indentation-preserving -> fuzzy) is adopted but enhanced with rapidfuzz (C++ backend) instead of Aider's difflib for the fuzzy tier. Aider also has a more complex two-model "architect mode" that Shipyard simplifies into a 3-agent LangGraph pipeline.

#### SWE-Agent -- Tool Design (Confidence: HIGH)

**What Shipyard borrows:** Tool design philosophy and the edit-test-fix loop.

SWE-Agent's core insight: **tool design matters more than prompt engineering**. Their Agent-Computer Interface (ACI) exposes:
- Granular commands: `find_file`, `search_file`, `search_dir`
- Context-limited output: 100-line file viewer windows to prevent context overflow
- Line-number annotated views for precise editing
- Built-in linter that automatically rejects syntactically invalid edits

Key lessons:
- **Absolute file paths eliminate path errors.** No relative paths, no cd confusion.
- **Linting after every edit** catches syntax errors immediately, before the agent moves on.
- **Minimal agent = effective agent:** A 100-line agent scored 76.8% on SWE-bench, proving that simplicity beats complexity.
- **Edit-test-fix loop:** Edit, run tests, fix failures -- this cycle is the core agent pattern.

**What Shipyard does differently:** SWE-Agent uses Docker containers for environment isolation (via SWE-ReX). Shipyard operates directly on the local filesystem with git-based rollback instead of container isolation. SWE-Agent's line-range editing is replaced with anchor-based search/replace (more robust to line number drift).

#### OpenCode -- Context Management (Confidence: HIGH)

**What Shipyard borrows:** Token-aware context compaction and the dual-agent architecture.

OpenCode's key innovations:
- **Dual-agent system:** Plan agent (reasoning, no file changes) + Build agent (code edits, command execution). Maps directly to Shipyard's Planner/Coder split.
- **Auto-compact:** Automatically summarizes conversation when approaching context window limits. Preserves: goal, instructions, discoveries, accomplished work, relevant files.
- **Session persistence via SQLite:** Persists conversation state across terminal sessions -- maps to LangGraph's checkpointer pattern.
- **Event-driven messaging:** Agents communicate via structured events, not raw message passing.

**What Shipyard does differently:** OpenCode supports multiple LLM providers (Shipyard is OpenAI-only). OpenCode's MCP/ACP integration is broader than needed. Shipyard uses LangGraph's native state management instead of OpenCode's custom event bus.

### File Editing Strategy Justification

**Chosen strategy:** Anchor-based replacement (search/replace blocks) with 4-tier fallback matching.

**Why not the alternatives:**
| Strategy | Why Rejected |
|----------|-------------|
| Unified diff (git-style patches) | LLMs struggle to produce well-formed diffs consistently. Aider proved search/replace is more reliable. |
| Line-range replacement | Fragile when line numbers drift (e.g., after a previous edit in the same file). SWE-Agent uses this but mitigates with re-reading. |
| AST-based editing | Language-specific, requires per-language parsers. Explicitly out of scope per REQUIREMENTS.md. |

**Failure modes and mitigations:**
1. **SEARCH block not found (exact):** Fall through to whitespace-insensitive matching
2. **Whitespace-insensitive fails:** Fall through to indentation-preserving matching
3. **Indentation-preserving fails:** Fall through to fuzzy matching (rapidfuzz, threshold ~0.7)
4. **Fuzzy match finds multiple candidates:** Request more context from the LLM (EDIT-08)
5. **All matching fails:** Roll back via git snapshot, re-read file, retry with full file context
6. **Syntax error after edit:** Validate with `ast.parse` (Python) or bracket matching (generic), roll back if invalid (EDIT-03)

## Common Pitfalls

### Pitfall 1: Python Version Mismatch
**What goes wrong:** System Python is 3.14, but CLAUDE.md specifies 3.12. Some C extensions (tree-sitter, rapidfuzz) may not have 3.14 wheels.
**Why it happens:** macOS Homebrew installs latest Python. No version management tool is installed.
**How to avoid:** Install uv first, then use `uv python install 3.12` to get the correct version. Configure `.python-version` file to pin 3.12.
**Warning signs:** Import errors from C extension packages, `pip install` compilation failures.

### Pitfall 2: uv vs pip install -e . Semantics
**What goes wrong:** Phase 1 success criterion says `pip install -e .` must succeed, but D-12 says use uv.
**Why it happens:** uv uses its own virtual environment management. `uv pip install -e .` works but requires a uv-managed venv.
**How to avoid:** Use `uv pip install -e ".[dev]"` inside a uv-created venv. Also verify that `pip install -e .` works for evaluators who may not have uv.
**Warning signs:** "No module named 'shipyard'" after install.

### Pitfall 3: PRESEARCH.md Format Mismatch
**What goes wrong:** Writing PRESEARCH.md as a free-form research document instead of following the 13-question checklist format from Shipyard.pdf.
**Why it happens:** The CONTEXT.md decisions describe content style but not structure. The exact template is in the PDF appendix.
**How to avoid:** Follow the Shipyard.pdf "Appendix: Pre-Search Checklist" exactly -- Phase 1 (questions 1-2), Phase 2 (questions 3-8), Phase 3 (questions 9-13).
**Warning signs:** Reviewers can't find answers to specific checklist questions.

### Pitfall 4: Missing GitHub Initialization
**What goes wrong:** Project is scaffolded locally but not pushed to GitHub. DLVR-06 requires GitHub repository.
**Why it happens:** Focus on code structure, forget the repo requirement.
**How to avoid:** `git init`, create GitHub repo via `gh repo create`, push with README before phase is "done."
**Warning signs:** No remote URL configured.

### Pitfall 5: Entry Point Before Code
**What goes wrong:** pyproject.toml defines `[project.scripts] shipyard = "shipyard.interface.cli:main"` but the `main` function doesn't exist yet.
**Why it happens:** Entry points are validated at install time in some configurations.
**How to avoid:** Create a minimal `main()` function in `shipyard/interface/cli.py` that just passes or prints a version string. This satisfies the entry point without implementing the CLI.
**Warning signs:** `pip install -e .` succeeds but `shipyard` command fails.

### Pitfall 6: hatchling vs setuptools Build Backend
**What goes wrong:** Using setuptools as build backend with flat layout can cause discovery issues.
**Why it happens:** setuptools requires explicit package configuration for flat layout.
**How to avoid:** Use hatchling as the build backend. It handles flat layout discovery automatically. Include `[build-system] requires = ["hatchling"]`.
**Warning signs:** `ModuleNotFoundError` after `pip install -e .`.

## Code Examples

### Minimal pyproject.toml (verified pattern)

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "shipyard"
version = "0.1.0"
description = "An autonomous coding agent that makes surgical file edits"
readme = "README.md"
requires-python = ">=3.12"
dependencies = [
    "langgraph>=1.1.0",
    "langchain-openai>=1.1.11",
    "openai>=2.30.0",
    "fastapi[standard]>=0.135.2",
    "pydantic>=2.12.5",
    "langsmith>=0.7.22",
    "tree-sitter>=0.25.2",
    "tree-sitter-language-pack>=0.4.0",
    "rapidfuzz>=3.14.3",
    "gitpython>=3.1.46",
    "python-dotenv>=1.0.0",
    "langgraph-checkpoint-sqlite>=2.0.0",
    "httpx>=0.27.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.24.0",
    "ruff>=0.8.0",
]

[project.scripts]
shipyard = "shipyard.interface.cli:main"

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"

[tool.ruff]
target-version = "py312"
line-length = 88

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W"]
```

### Placeholder Module Template (D-06)

```python
"""Shipyard [Layer Name] Layer.

[1-2 sentences describing purpose and what this layer will contain
when implemented in later phases.]
"""
```

### Minimal CLI Entry Point (avoids Pitfall 5)

```python
"""Shipyard CLI interface.

Accepts natural language instructions and sends them to the FastAPI server
for agent execution. Implements the client side of the persistent loop.
"""


def main() -> None:
    """Entry point for the shipyard CLI command."""
    print("Shipyard v0.1.0 - not yet implemented")


if __name__ == "__main__":
    main()
```

### Import Verification Script

```python
"""Verify all core dependencies are importable after pip install -e ."""

def verify_imports():
    imports = [
        ("langgraph", "langgraph"),
        ("langchain_openai", "langchain-openai"),
        ("openai", "openai"),
        ("fastapi", "fastapi"),
        ("pydantic", "pydantic"),
        ("langsmith", "langsmith"),
        ("tree_sitter", "tree-sitter"),
        ("tree_sitter_language_pack", "tree-sitter-language-pack"),
        ("rapidfuzz", "rapidfuzz"),
        ("git", "gitpython"),
        ("dotenv", "python-dotenv"),
    ]
    for module, package in imports:
        try:
            __import__(module)
            print(f"  OK: {module} ({package})")
        except ImportError as e:
            print(f"  FAIL: {module} ({package}) - {e}")

if __name__ == "__main__":
    verify_imports()
```

### .env.example Template

```bash
# OpenAI
OPENAI_API_KEY=sk-your-key-here

# LangSmith Tracing
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls-your-key-here
LANGCHAIN_PROJECT=shipyard

# Agent Config
SHIPYARD_MODEL_PLANNER=gpt-5.4
SHIPYARD_MODEL_CODER=gpt-5.3-codex
SHIPYARD_MODEL_REVIEWER=gpt-5.4
```

### .gitignore (Python standard + project specifics)

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.egg-info/
dist/
build/
*.egg

# Virtual environments
.venv/
venv/
env/

# IDE
.vscode/
.idea/
*.swp
*.swo

# Environment
.env
.env.local

# OS
.DS_Store
Thumbs.db

# Testing
.pytest_cache/
.coverage
htmlcov/

# Ruff
.ruff_cache/

# uv
.python-version
```

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python 3.12 | Runtime (CLAUDE.md) | -- | -- | Install via `uv python install 3.12`. Python 3.14.3 is available but 3.12 is specified. |
| uv | Package management (D-12) | -- | -- | Install via `curl -LsSf https://astral.sh/uv/install.sh \| sh`. No fallback -- it is a locked decision. |
| git | Version control | Yes | 2.50.1 | -- |
| gh | GitHub CLI (DLVR-06) | Yes | 2.87.2 | -- |
| pip | Fallback installer | Yes | 26.0 | -- |

**Missing dependencies with no fallback:**
- `uv` -- Must be installed. Locked decision D-12.
- Python 3.12 -- Must be installed via uv. System Python 3.14 might work but is untested with all dependencies.

**Missing dependencies with fallback:**
- None. All missing items must be installed.

**Resolution strategy:**
1. Install uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`
2. Install Python 3.12: `uv python install 3.12`
3. Create venv: `uv venv --python 3.12`
4. Proceed with package setup

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest (latest) + pytest-asyncio |
| Config file | pyproject.toml `[tool.pytest.ini_options]` (Wave 0 -- must create) |
| Quick run command | `uv run pytest tests/ -x -q` |
| Full suite command | `uv run pytest tests/ -v` |

### Phase Requirements to Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| DLVR-01 | PRESEARCH.md exists with required content | smoke | `test -f PRESEARCH.md && echo OK` | -- Wave 0 |
| DLVR-06 | GitHub repo initialized with README | smoke | `git remote -v && test -f README.md && echo OK` | -- Wave 0 |
| SC-1 | `pip install -e .` succeeds | integration | `uv pip install -e . && python -c "import shipyard"` | -- Wave 0 |
| SC-2 | All core deps importable | integration | `python scripts/verify_imports.py` | -- Wave 0 |
| SC-3 | 5-layer directory structure exists | smoke | `python -c "from shipyard import core, interface, orchestration, tools, safety, observability"` | -- Wave 0 |

### Sampling Rate
- **Per task commit:** `uv run pytest tests/ -x -q`
- **Per wave merge:** `uv run pytest tests/ -v` + manual PRESEARCH.md content review
- **Phase gate:** All imports pass + PRESEARCH.md follows 13-question template + GitHub repo accessible

### Wave 0 Gaps
- [ ] `pyproject.toml` -- must be created with pytest config
- [ ] `tests/` directory -- must be created (D-07)
- [ ] `scripts/verify_imports.py` -- import verification script
- [ ] uv installation on machine
- [ ] Python 3.12 installation on machine

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| setup.py + requirements.txt | pyproject.toml + uv.lock | 2024-2025 | Single config file, reproducible builds, faster installs |
| setuptools build backend | hatchling (or flit/pdm) | 2023-2024 | Better defaults for flat layout, less configuration |
| pip + venv manual management | uv (venv + install + python management) | 2024 | 10-100x faster installs, built-in Python version management |
| tree-sitter-languages | tree-sitter-language-pack | Feb 2024 | Old package unmaintained, new package actively maintained |

## Open Questions

1. **Python 3.14 compatibility with C extensions**
   - What we know: CLAUDE.md says 3.12 is the "stable sweet spot" and notes "3.13/3.14 exist but some C extensions lag behind"
   - What's unclear: Whether tree-sitter and rapidfuzz have 3.14 wheels available
   - Recommendation: Install Python 3.12 via uv to avoid the risk entirely. Use `.python-version` to pin.

2. **uv.lock vs pip install -e . for evaluators**
   - What we know: D-12 locks uv. Phase 1 success criterion says `pip install -e .`
   - What's unclear: Whether evaluators will have uv installed
   - Recommendation: pyproject.toml with hatchling works with both `pip install -e .` and `uv pip install -e .`. The README should document both paths.

## Project Constraints (from CLAUDE.md)

- **Tech stack locked:** Python + FastAPI + LangGraph + OpenAI SDK + LangSmith
- **LLM provider:** OpenAI only (GPT-5.4 + GPT-5.3-Codex)
- **File editing:** Must be genuinely surgical -- no full-file rewrites
- **No mocking:** Run against real code at all stages
- **Tracing:** Every agent run must be traceable via LangSmith
- **GSD Workflow:** Must use GSD commands for all file changes
- **Version pinning:** Minimum bounds (>=) in pyproject.toml, uv.lock for exact reproducibility

## Sources

### Primary (HIGH confidence)
- Shipyard.pdf -- Full project specification, Pre-Search Checklist template (13 questions), submission requirements, evaluation criteria
- CLAUDE.md -- Technology stack with exact versions, all locked decisions
- .planning/PROJECT.md -- Architecture decisions, open-source research summary
- .planning/phases/01-project-foundation-pre-research/01-CONTEXT.md -- All 14 locked implementation decisions

### Secondary (MEDIUM confidence)
- [Aider Edit Formats](https://aider.chat/docs/more/edit-formats.html) -- 6 edit format types, search/replace block syntax
- [SWE-Agent Architecture](https://swe-agent.com/latest/background/architecture/) -- ACI design, tool granularity, Docker-based isolation
- [OpenCode GitHub](https://github.com/opencode-ai/opencode) -- Dual-agent system, SQLite persistence, auto-compact
- [Python Packaging Guide: src vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/) -- Flat layout is appropriate for this project
- [uv Projects Guide](https://docs.astral.sh/uv/guides/projects/) -- pyproject.toml configuration, Python version management
- [Code Surgery: How AI Assistants Make Precise Edits](https://fabianhertwig.com/blog/coding-assistants-file-edits/) -- Comparison of edit strategies across tools

### Tertiary (LOW confidence)
- [OpenCode Context Management Guide](https://datalakehousehub.com/blog/2026-03-context-management-opencode/) -- Third-party analysis, not official docs
- [OpenHands vs SWE-Agent comparison](https://localaimaster.com/blog/openhands-vs-swe-agent) -- Community comparison, details may be imprecise

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- All versions locked in CLAUDE.md, verified via prior research
- Architecture: HIGH -- Flat layout and 5-layer structure locked in CONTEXT.md decisions
- Pitfalls: HIGH -- Environment gaps discovered via direct probing (uv and Python 3.12 missing)
- PRESEARCH.md content: HIGH -- Exact template from Shipyard.pdf, agent research from official sources
- Open-source agent research: MEDIUM -- Based on web search + official docs, not source code reading

**Research date:** 2026-03-27
**Valid until:** 2026-04-27 (stable -- all decisions are locked, no moving targets)
