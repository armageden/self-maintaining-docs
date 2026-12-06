# Brownfield Migration & Amnesic Walk Test

Read this reference when upgrading existing messy docs (brownfield repos) or
running Phase 6 final verification.

## 1. Brownfield Migration Protocol (Safe Restructure)

Never delete, move, or overwrite existing docs in a single unreviewed pass:

1. **Inventory first (read-only):** List existing `README.md`, `docs/`, ADRs,
   and AI configs (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/`,
   `.github/copilot-instructions.md`, etc.). Note last-modified context and
   existing domain knowledge that must be preserved.
2. **Classify every existing file by reality & role:**
   - **Universe:** `live` (matches current code), `leftover` (legacy path still
     on disk), or `ghost` (describes removed/unbuilt features—do not treat as
     active spec).
   - **Role:** Router (`AGENTS.md`), Reference (`docs/NN-*`), How-To
     (`docs/00-how-to/`), ADR (`docs/99-design-decisions/`), or Stale/Duplicate.
3. **Audit referrers before moving:** Search inside the repo (`grep -rn`) for
   links, scripts, CI jobs, or code comments pointing at any doc you plan to
   move. Ask the user about **external consumers** (wikis, issue templates,
   other repos, onboarding links, scheduled jobs) that hardcode doc paths.
4. **Check case-folding collisions:** On macOS/Windows, renaming `readme.md`
   -> `README.md` or `context.md` -> `CONTEXT.md` can silently collide. Surface
   any case-insensitive target conflict before moving.
5. **Approval gate for moves/removals:** If restructuring or archiving
   existing docs (beyond fixing clearly broken paths or syncing stale flags),
   present the proposed migration map (`old path -> new path | archive`) and get
   user approval first. Never delete valid domain knowledge; merge it in place.
6. **Consolidate AI config shadowing:** Keep `AGENTS.md` as the single source of
   truth. Convert duplicate `CLAUDE.md` / `GEMINI.md` rules into one-line
   pointers (`@AGENTS.md` / `@./AGENTS.md`) after migrating any unique rules
   into `AGENTS.md` or `docs/`.

## 2. Phase 6 Amnesic Walk Test

Passing `docs-check.py` proves links and coverage exist—it does **not** prove
a fresh agent can navigate the repo cleanly. Walk the system cold as an agent
with zero session memory:

1. **2-Hop Discovery:** Open `AGENTS.md` only. Pick two realistic tasks (e.g.,
   "modify auth middleware" and "add a new CLI subcommand"). Can you identify
   the exact target doc and source entry point within `AGENTS.md` plus at most
   two reads?
2. **Token Budget:** Does `AGENTS.md` + the relevant `00-overview.md` + one
   target doc stay under ~8,000 tokens (and `AGENTS.md` <= 80 lines, or <= 120
   in Micro tier)? If not, split large docs or move detail out of `AGENTS.md`.
3. **Code Reality:** Open a reference page. Does every cited path, `symbols:`
   entry, and command exist in code, and are `leftover`/`ghost` items clearly
   marked?
4. **Blast Radius:** Does the doc's `## Change Impact` answer what breaks
   (`Hits`) and what lookalike does *not* break (`Does not hit`)?
5. **How-To Executability:** Open a `docs/00-how-to/` recipe. Could an agent
   follow its numbered steps and run its verification command without guessing?

If any walk step fails, split, tighten, or move files until the walk succeeds.
