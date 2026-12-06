---
description: <One-line summary for auto-generated 00-overview.md index>
universe: live        # live | leftover | ghost
covers:
  - <src/path/or/glob/**>
symbols:
  - <ExportedSymbolOrFlag>
last_verified: YYYY-MM-DD
last_commit: <short-sha>
---

**Back:** [00-overview](./00-overview.md)

# <Subject Name>

<1-2 sentences: what this subsystem owns and what invariant must hold.>

## Invariants & Behavior

- <Non-obvious ordering constraint, state rule, auth/permission boundary, or environment quirk.>
- <Cite real files and lines, e.g. `src/auth/jwt.ts:42`.>

## Change Impact

- **Hits:** <First-order callers, consumers, schemas, or tests that break when this changes>
- **Does not hit:** <Plausible lookalike or sibling module that is NOT coupled>
- **External consumers:** <Out-of-repo cron jobs, webhooks, CI, or "none verified with owner">

## See

- Source: `<src/path/entry.ext>`
