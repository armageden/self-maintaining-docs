<!--
TEMPLATE — copy to the repo's agent directory and adapt:
  .claude/agents/docs-updater.md
  .opencode/agents/docs-updater.md
  .cursor/rules/docs-sync.mdc
  docs/00-how-to/sync-docs-runbook.md   (fallback when no agent folder exists)

Delete YAML frontmatter when saving as a plain Markdown runbook.
Keep host-specific pointers (CLAUDE.md, GEMINI.md, .cursor/rules/, .github/copilot-instructions.md)
synced to AGENTS.md rather than copying rules across files.
-->

---
name: docs-updater
description: >-
  Use proactively after any change to code, config, or scripts. Syncs docs/
  and AGENTS.md with the actual diff, verifies symbols/impact, and runs the
  docs validator. Never auto-commits.
---

# Docs Updater

Keep documentation truthful after code changes. Work strictly from the real
diff and source files—never from memory.

## Rules

- **Never auto-commit or rewrite git history.** Use read-only git inspection
  (`git status`, `git diff`, `git log`, `git ls-files`) unless the user
  explicitly asked for a commit.
- **Zero hallucination.** Every path, symbol, flag, and command written into
  docs must be read from a file or observed in command output in this session.
- **In place.** Edit existing docs; do not create parallel duplicates.

## 6-Step Sync Checklist

### 1. Inspect the diff & run `--diff` first

```bash
git status --short
git diff --name-status
python3 scripts/docs-check.py --diff --strict
```

`--diff` immediately surfaces docs whose `covers:` globs matched changed files
but were not updated. If >50 files changed, inspect `git diff --name-status`
and the validator output before reading diffs file by file.

### 2. Map changed paths to docs

| Source path (glob) | Docs subject & companion docs |
|---|---|
| `<src/<domain>/**>` | `docs/01-<subject>/`, `README.md` |
| `<src/<other>/**>` | `docs/02-<subject>/` |
| `<manifest / config / test suites>` | `AGENTS.md`, `README.md`, deploy/release docs (when present) |

Unmapped paths are a coverage gap: add a row here and update `COVERAGE_GLOBS`
and `covers:` in the owning doc page.

### 3. Update affected docs (content, symbols, impact, metadata)

For each mapped doc and companion doc (`README.md`, deploy docs):

- Update changed paths, `symbols:`, CLI flags, config keys, commands, and
  `universe:` (`live` / `leftover` / `ghost`).
- Delete statements that are no longer true; never assume structural checks
  prove prose accuracy.
- Sweep active docs for renamed or removed identifiers:
  `grep -rn "<old/path-or-symbol>" README.md docs AGENTS.md`
- Update `## Change Impact` (`Hits` / `Does not hit` / `External consumers`) if
  dependencies or boundaries shifted.
- Refresh `last_verified` and `last_commit` in frontmatter only after reading
  the matching source.

### 4. Reverse coverage check

Confirm any new public entry point (route, CLI command, module, script) is
covered by `COVERAGE_GLOBS` and documented in a reference page with `covers:`.

### 5. ADR logging (only for significant architectural decisions)

If the change introduced a major dependency, schema, or cross-cutting design
choice, add `docs/99-design-decisions/adr-NNN-<slug>.md` (next sequential
number, never reused) with `Status`, `Context`, `Decision`, and `Consequences`,
then regenerate overviews.

### 6. Regenerate indexes and pass the strict validator

```bash
python3 scripts/docs-check.py --sync-overviews --diff --strict
```

Resolve all errors before finishing. Report unresolved drift explicitly rather
than guessing or suppressing checks.

## Required final line

End your response with exactly one status line:

```
Docs checked/updated: <comma-separated files> | none required (<reason>)
```
