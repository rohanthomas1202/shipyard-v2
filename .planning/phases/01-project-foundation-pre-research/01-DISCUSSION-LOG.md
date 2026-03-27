# Phase 1: Project Foundation + Pre-Research - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-03-27
**Phase:** 01-project-foundation-pre-research
**Areas discussed:** PRESEARCH.md depth, Project structure, README & repo setup, Dependency mgmt

---

## PRESEARCH.md Depth

### Which open-source agents to cover

| Option | Description | Selected |
|--------|-------------|----------|
| Aider + SWE-Agent + OpenCode | The three already researched in PROJECT.md. Deep coverage since they directly inform design. | ✓ |
| Add Devon/Devin analysis | Include Devon for its multi-step planning approach | |
| Add Cursor/Windsurf analysis | Include IDE-integrated agents for contrast | |
| Add Claude Code analysis | Include Claude Code for tool design patterns | |

**User's choice:** Aider + SWE-Agent + OpenCode
**Notes:** Stick with the three already researched — they directly inform Shipyard's design.

### Detail level per agent

| Option | Description | Selected |
|--------|-------------|----------|
| Focused extraction | 2-3 paragraphs per agent focused on what Shipyard borrows | ✓ |
| Comprehensive breakdown | Full architecture overview (5+ paragraphs each) | |
| Comparison table only | Side-by-side table, minimal prose | |

**User's choice:** Focused extraction
**Notes:** None

### Architecture narrative emphasis

| Option | Description | Selected |
|--------|-------------|----------|
| Decision justifications | Why each approach was chosen, with alternatives considered | ✓ |
| Design narrative | Story of how architecture was designed | |
| Technical specification | Formal spec with diagrams and interface contracts | |

**User's choice:** Decision justifications
**Notes:** None

### PDF references

| Option | Description | Selected |
|--------|-------------|----------|
| Reference the PDF | Cite specific requirements from Shipyard.pdf | ✓ |
| Stand alone | Self-contained, no PDF dependency | |
| You decide | Claude's discretion | |

**User's choice:** Reference the PDF
**Notes:** None

---

## Project Structure

### Directory layout

| Option | Description | Selected |
|--------|-------------|----------|
| Flat package | shipyard/ with subpackages per layer (interface, orchestration, tools, safety, observability, core) | ✓ |
| Domain-grouped | Group by feature domain (editing, agents, server, tools) | |
| You decide | Claude picks | |

**User's choice:** Flat package
**Notes:** Selected after viewing preview of the directory tree.

### Placeholder content

| Option | Description | Selected |
|--------|-------------|----------|
| Docstring + pass | Each module has docstring explaining purpose + pass | ✓ |
| Stub classes/functions | Key classes with NotImplementedError | |
| Empty __init__.py only | Just package structure | |

**User's choice:** Docstring + pass
**Notes:** None

### Test structure

| Option | Description | Selected |
|--------|-------------|----------|
| Mirror structure | tests/ mirrors shipyard/ with empty test files, pytest configured | ✓ |
| Flat tests/ dir | Single tests/ directory | |
| No tests yet | Skip test setup | |

**User's choice:** Mirror structure
**Notes:** None

### Package name

| Option | Description | Selected |
|--------|-------------|----------|
| shipyard | Simple, matches project name | ✓ |
| shipyard-agent | More specific, distinguishes from Ship app | |
| You decide | Claude picks | |

**User's choice:** shipyard
**Notes:** None

---

## README & Repo Setup

### README content

| Option | Description | Selected |
|--------|-------------|----------|
| Setup + architecture overview | Description, setup guide, architecture overview, tech stack table | ✓ |
| Minimal setup only | Just clone and install instructions | |
| Full project README | Complete template with all sections | |

**User's choice:** Setup + architecture overview
**Notes:** None

### Branch strategy

| Option | Description | Selected |
|--------|-------------|----------|
| main only | Commit directly to main, branch for experiments | ✓ |
| main + dev | Develop on dev, merge to main at phase boundaries | |
| Feature branches | Branch per phase, PR into main | |

**User's choice:** main only
**Notes:** None

### CI/CD

| Option | Description | Selected |
|--------|-------------|----------|
| Skip for now | No GitHub Actions yet, add in Phase 2+ | ✓ |
| Basic CI now | GitHub Actions with pytest + ruff | |
| You decide | Claude's discretion | |

**User's choice:** Skip for now
**Notes:** None

---

## Dependency Management

### Package manager

| Option | Description | Selected |
|--------|-------------|----------|
| pyproject.toml | Modern Python standard, pip install -e . | |
| pyproject.toml + uv | uv for speed, uv.lock for reproducibility | ✓ |
| requirements.txt | Classic approach | |

**User's choice:** pyproject.toml + uv
**Notes:** User chose uv over plain pip for speed.

### Version pinning

| Option | Description | Selected |
|--------|-------------|----------|
| Compatible release (~=) | Pin to compatible release, allows patches | |
| Exact pins (==) | Maximum reproducibility | |
| Minimum bounds (>=) | Set minimum versions only, most flexible | ✓ |

**User's choice:** Minimum bounds (>=)
**Notes:** uv.lock handles exact reproducibility, so minimum bounds in pyproject.toml is sufficient.

### Dev dependency separation

| Option | Description | Selected |
|--------|-------------|----------|
| Optional extras [dev] | Dev tools in [project.optional-dependencies.dev] | ✓ |
| All in one | Everything in [project.dependencies] | |
| You decide | Claude's discretion | |

**User's choice:** Optional extras [dev]
**Notes:** None

---

## Claude's Discretion

- Exact file names within subpackages
- .gitignore contents and .env.example template
- pyproject.toml metadata fields

## Deferred Ideas

None — discussion stayed within phase scope
