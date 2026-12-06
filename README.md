# self-maintaining-docs

An open [Agent Skills](https://agentskills.io) skill that sets up a code-grounded, mechanically verified documentation system in any repository—kept in sync with code changes through agent workflows, git-diff staleness checks, and CI gates without external SaaS.

## What it builds

- **Scale-aware structure:** Micro tier (`< ~15` source files) uses only a lean `AGENTS.md` + `docs-check` without unnecessary `docs/NN-*` folders; Small, Medium, and Monorepo tiers scaffold modular `docs/NN-*` reference folders, `docs/00-how-to/` task recipes, and `docs/99-design-decisions/` ADRs.
- **Lean `AGENTS.md` router:** Caps root routing at `<= 80` lines (`<= 120` in Micro tier) and `<= 8` index rows, using one-line pointers for tools that shadow it (`CLAUDE.md` → `@AGENTS.md`, `GEMINI.md` → `@./AGENTS.md`).
- **Code-reality & blast-radius modeling:** Templates track `universe` (`live` | `leftover` | `ghost`), `covers:` globs, `symbols:`, `## Change Impact` (`Hits` / `Does not hit` / `External consumers`), and `## See` source links.
- **3-layer docs-sync enforcement:**
  1. Agent status line (`Docs checked/updated: ...`) + [docs-updater runbook](assets/docs-updater-runbook.md).
  2. Advisory pre-commit / Stop hook (`docs-check.py --diff --warn-only`).
  3. Blocking CI check (`docs-check.py --strict --diff <base>`).
- **Zero-dependency validator (`scripts/docs-check.py`):** Checks backticked paths (including `README.md`), `package.json` / `Makefile` commands, `00-overview.md` coverage, backlinks, relative links, `#heading` anchors, reverse entry-point coverage (`COVERAGE_GLOBS`), `covers:`/`symbols:` verification, git-diff staleness (`--diff`), and auto-generated overviews (`--sync-overviews`).

## Install

Keep the folder named `self-maintaining-docs` so the directory name matches `name:` in `SKILL.md`.

| Client | Target directory |
|---|---|
| Codex / Gemini CLI / Cross-agent | `~/.agents/skills/self-maintaining-docs` (or `.agents/skills/` in a repo) |
| Claude Code | `~/.claude/skills/self-maintaining-docs` (or `.claude/skills/` in a project) |
| Cursor / OpenCode / Copilot | That client's skills directory |

Then prompt your agent:

- *"Set up self-maintaining documentation for this repository."*
- *"Audit our existing `docs/` and `AGENTS.md` against the codebase for drift."*
- *"Add a `docs:check` validator and wire diff-based docs checks into CI."*

## Validator Quick Reference

```bash
# Validate a repository
python3 scripts/docs-check.py --root /path/to/repo --strict

# Fail if code files matched by a doc's `covers:` changed without updating the doc
python3 scripts/docs-check.py --diff --strict

# Regenerate AUTO-INDEX tables inside docs/NN-*/00-overview.md before validating
python3 scripts/docs-check.py --sync-overviews --strict

# Machine-readable CI output
python3 scripts/docs-check.py --json --diff origin/main
```

## Repository Contents

- `SKILL.md` — skill instructions and 6-phase workflow.
- `scripts/docs-check.py` — standard-library Python 3 validator and overview index syncer.
- `assets/` — templates (`agents-md-snippet.md`, `doc-page-template.md`, `docs-updater-runbook.md`).
- `references/` — disclosed guides (`enforcement.md`, `brownfield-and-walk-test.md`).
- `evals/` — automated validator test suite (`test_docs_check.py`) plus trigger and prompt eval specs (`trigger_queries.json`, `evals.json`).

## Development & Tests

```bash
python3 -B evals/test_docs_check.py -v
```

MIT License — see [LICENSE](LICENSE).
