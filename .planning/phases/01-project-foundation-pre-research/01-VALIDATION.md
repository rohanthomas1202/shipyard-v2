---
phase: 1
slug: project-foundation-pre-research
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-27
---

# Phase 1 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 7.x |
| **Config file** | pyproject.toml `[tool.pytest.ini_options]` — created in Wave 1 |
| **Quick run command** | `uv run pytest tests/ -x -q` |
| **Full suite command** | `uv run pytest tests/ -v` |
| **Estimated runtime** | ~5 seconds |

---

## Sampling Rate

- **After every task commit:** Run `uv run pytest tests/ -x -q`
- **After every plan wave:** Run `uv run pytest tests/ -v`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** 10 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 01-01-01 | 01 | 1 | DLVR-06 | integration | `uv run python -c "import shipyard"` | ❌ W0 | ⬜ pending |
| 01-01-02 | 01 | 1 | DLVR-06 | integration | `uv run pytest tests/test_imports.py -v` | ❌ W0 | ⬜ pending |
| 01-02-01 | 02 | 2 | DLVR-01 | file check | `test -f PRESEARCH.md` | ❌ W0 | ⬜ pending |
| 01-02-02 | 02 | 2 | DLVR-01 | content | `grep -c "##" PRESEARCH.md` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_imports.py` — verify all core dependencies importable
- [ ] `tests/conftest.py` — shared fixtures (minimal for Phase 1)
- [ ] pytest configured in pyproject.toml `[tool.pytest.ini_options]`

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| README contains architecture overview | DLVR-06 | Content quality judgment | Read README.md, verify 5-layer architecture section exists with diagram |
| PRESEARCH.md research depth | DLVR-01 | Content quality judgment | Read PRESEARCH.md, verify 2+ agents researched with Shipyard borrowing analysis |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 10s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
