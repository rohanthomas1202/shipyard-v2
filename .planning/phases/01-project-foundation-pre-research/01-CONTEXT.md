# Phase 1: Project Foundation + Pre-Research - Context

**Gathered:** 2026-03-27
**Status:** Ready for planning

<domain>
## Phase Boundary

Scaffold the Shipyard project structure (directory layout, package configuration, dependencies), initialize the GitHub repository with README, and write the PRESEARCH.md deliverable capturing open-source agent research and architecture decision justifications. No agent code is written — only the foundation and research document.

</domain>

<decisions>
## Implementation Decisions

### PRESEARCH.md Content
- **D-01:** Cover three agents: Aider, SWE-Agent, and OpenCode. No additional agents needed.
- **D-02:** Focused extraction style — 2-3 paragraphs per agent focused on what Shipyard borrows (Aider's edit format, SWE-Agent's tool design, OpenCode's context management). Skip irrelevant features.
- **D-03:** Architecture narrative emphasizes decision justifications — why each approach was chosen (anchor-based editing, LangGraph, tiered models), with alternatives considered and trade-offs weighed.
- **D-04:** Reference Shipyard.pdf directly — cite specific requirements where decisions align. Shows research informed real constraints.

### Project Structure
- **D-05:** Flat package layout: `shipyard/` with subpackages for each layer — `interface/`, `orchestration/`, `tools/`, `safety/`, `observability/`, `core/`. One level deep.
- **D-06:** Placeholder modules contain a docstring explaining purpose + `pass`. Minimal but importable.
- **D-07:** `tests/` directory mirrors `shipyard/` structure with empty test files. pytest configured in pyproject.toml.
- **D-08:** Package name is `shipyard`. Import as `import shipyard`.

### README & Repo Setup
- **D-09:** README contains: project description, setup guide (clone/install/run), architecture overview with 5-layer diagram, and tech stack table. Satisfies DLVR-06.
- **D-10:** Single `main` branch — commit directly. Branch only for experiments if needed.
- **D-11:** No CI/CD in Phase 1. Add GitHub Actions (pytest + ruff) when there's actual code to validate (Phase 2+).

### Dependency Management
- **D-12:** Use `pyproject.toml` with `uv` as package manager. `uv.lock` for reproducible installs.
- **D-13:** Version pinning: minimum bounds (`>=`) — e.g., `langgraph>=1.1.0`. uv.lock handles exact reproducibility.
- **D-14:** Dev dependencies in `[project.optional-dependencies.dev]` — pytest, ruff, pytest-asyncio. Install with `pip install -e .[dev]` or `uv pip install -e .[dev]`.

### Claude's Discretion
- Exact file names within subpackages (e.g., whether `tools/` has one file per tool or grouped files)
- `.gitignore` contents and `.env.example` template
- pyproject.toml metadata fields (author, license, classifiers)

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project Spec
- `Shipyard.pdf` — Full project specification from Gauntlet AI. Contains submission requirements, evaluation criteria, and the Ship app rebuild scope.

### Project Planning
- `.planning/PROJECT.md` — Core value, constraints, architecture decisions locked, open-source research context
- `.planning/REQUIREMENTS.md` — All 48 v1 requirements with phase mapping. Phase 1 covers DLVR-01 (PRESEARCH.md) and DLVR-06 (GitHub repo)
- `CLAUDE.md` — Technology stack with exact versions, recommended stack table, alternatives considered

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- None — greenfield project. No existing code.

### Established Patterns
- None yet. Phase 1 establishes the patterns all subsequent phases follow.

### Integration Points
- `pyproject.toml` must define entry points for CLI (`shipyard` command) that Phase 4 will implement
- Package structure must support `pip install -e .` as the Phase 1 success criterion

</code_context>

<specifics>
## Specific Ideas

No specific requirements — open to standard approaches. The key constraint is that `pip install -e .` must succeed and all core dependencies must be importable (Phase 1 success criterion #1).

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope

</deferred>

---

*Phase: 01-project-foundation-pre-research*
*Context gathered: 2026-03-27*
