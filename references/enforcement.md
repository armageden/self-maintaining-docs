# Docs-Gate Enforcement

Prose rules are context, not enforcement. Use three layers, strongest last.
When a repository uses a non-Python port (`scripts/docs-check.mjs`, Go, etc.),
substitute its command below.

| Layer | When it runs | Command | Failure behavior |
|---|---|---|---|
| 1. Status line | End of every task | none | Agent reports `Docs checked/updated: …` |
| 2. Hook | Pre-commit / stop | `docs-check --diff --warn-only` | Warns on broken links, stale `covers:` docs, missing symbols, or drift |
| 3. CI | Pull request / merge | `docs-check --strict --diff <base>` | Exits `1`, blocks merge |

Only add a local hook if the repo already uses a hook manager or the user
approves it. A blocking CI step is sufficient on its own.

## Layer 1 — status line

Every task that modifies code, config, or scripts ends with:

```
Docs checked/updated: docs/03-api/routes.md, AGENTS.md
Docs checked/updated: none required (test-only refactor; behavior and paths unchanged)
```

## Layer 2 — advisory hook

### pre-commit framework

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: docs-check
        name: docs structure & diff sync (advisory)
        entry: python3 scripts/docs-check.py --diff --warn-only
        language: system
        pass_filenames: false
        always_run: true
```

### Husky

```sh
# .husky/pre-commit
python3 scripts/docs-check.py --diff --warn-only || true
```

### Claude Code (vendor-specific)

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 scripts/docs-check.py --diff --warn-only"
          }
        ]
      }
    ]
  }
}
```

Verify the event/matcher shape against the installed host version before
adding it. On other hosts, use their post-edit/stop hook equivalent or skip.

## Layer 3 — blocking CI

### GitHub Actions

Use `fetch-depth: 0` (or fetch the base branch) so `--diff` can compare against
the PR base:

```yaml
- uses: actions/checkout@v4
  with:
    fetch-depth: 0

- name: Docs structure & diff sync
  run: |
    BASE_REF="${GITHUB_BASE_REF:-HEAD~1}"
    if [ -n "${GITHUB_BASE_REF:-}" ]; then
      BASE_REF="origin/${GITHUB_BASE_REF}"
    fi
    python3 scripts/docs-check.py --strict --diff "$BASE_REF"
```

`--strict` adds `#anchor` resolution, TOC checks, time-sensitive warnings,
`AGENTS.md` budget, per-doc line budget, and duplication warnings.

### Generic CI / Makefile

```make
docs-check:
	python3 scripts/docs-check.py --strict

docs-sync-overviews:
	python3 scripts/docs-check.py --sync-overviews
```

### Machine-readable output

```sh
python3 scripts/docs-check.py --json --diff origin/main > docs-check.json
```

JSON goes to stdout, diagnostics to stderr. Pass `--allow-empty-coverage` only
when the repo genuinely has no source entry points to cover.
