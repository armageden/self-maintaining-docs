<!--
TEMPLATE — copy into the repo-root AGENTS.md and replace <placeholders>.
Delete optional sections (like Name collisions) when they do not apply.

Budget: keep AGENTS.md <= 80 lines (<= 120 in Micro tier with no docs/ folder)
and <= 8 index rows. It routes; it does not hold content.

Tool pointers (never duplicate AGENTS.md):
- Claude Code: one-line CLAUDE.md containing `@AGENTS.md`
- Gemini CLI: one-line GEMINI.md containing `@./AGENTS.md`
- Cursor: `.cursor/rules/docs-sync.mdc` pointing to AGENTS.md
- GitHub Copilot: `.github/copilot-instructions.md` pointing to AGENTS.md
-->

# AGENTS.md — <Project Name>

Nearest source of truth for agents working here. In a monorepo, nested
`AGENTS.md` files override root instructions for their subtree.

## Project snapshot

- **Stack / tooling:** <languages, frameworks, package manager>
- **Setup:** `<install command>` · **Run:** `<dev command>`
- **Verify:** `<build>` · `<lint/typecheck>` · `<test>` · `<docs-check>`

## Knowledge base index

| Docs folder | Covers | Read when (skip otherwise) |
|---|---|---|
| `docs/00-how-to/` | Task recipes | **Implementing a recurring pattern** |
| `docs/01-<subject>/` | <subsystem / area> | <trigger condition> |
| `docs/02-<subject>/` | <subsystem / area> | <trigger condition> |
| `docs/99-design-decisions/` | ADRs (why) | Changing architecture or dependencies |

## Name collisions (optional)

| Domain / UI term | Code symbol / path | Notes |
|---|---|---|
| <Product term> | `<ActualSymbol>` | <Distinction if misleading> |

## Working rules

1. **Read before writing.** Verify paths, symbols, flags, and commands against source files; mark unverified claims `Unverified:` or omit them.
2. **Respect code reality.** Check `universe:` (`live` / `leftover` / `ghost`) and `## Change Impact` before modifying or extending a subsystem.
3. **Document only what code cannot say.** No directory trees, dependency dumps, or boilerplate. Keep detail in `docs/`, not here.
4. **Never commit secrets.** Name environment variables; redact values.
5. **Mandatory docs sync.** After ANY code, config, or script change, run `<docs-check --diff>` (and the docs-updater runbook), update affected docs, and end your final reply with:
   `Docs checked/updated: <comma-separated files> | none required (<reason>)`
