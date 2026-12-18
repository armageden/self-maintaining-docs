#!/usr/bin/env python3
"""Automated unit & integration tests for scripts/docs-check.py."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPT_SRC = SKILL_DIR / "scripts" / "docs-check.py"


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def run_git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    )


def run_check(
    repo: Path, *extra_args: str, script_path: Path | None = None
) -> subprocess.CompletedProcess[str]:
    script = script_path or (repo / "scripts" / "docs-check.py")
    return subprocess.run(
        [sys.executable, str(script), "--root", str(repo), *extra_args],
        capture_output=True,
        text=True,
        check=False,
    )


class DocsCheckTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="docs_check_test_"))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def install_script(
        self,
        coverage_globs: list[str] | None = None,
        sync_rules: list[tuple[str, str, str]] | None = None,
    ) -> Path:
        dst = self.tmp / "scripts" / "docs-check.py"
        text = SCRIPT_SRC.read_text(encoding="utf-8")
        if coverage_globs is not None:
            text = text.replace(
                'COVERAGE_GLOBS: list[str] = [\n    # "src/**/*.py",\n    # "scripts/*.sh",\n]',
                f"COVERAGE_GLOBS: list[str] = {coverage_globs!r}",
            )
        if sync_rules is not None:
            text = text.replace(
                "SYNC_RULES: list[tuple[str, str, str]] = []",
                f"SYNC_RULES: list[tuple[str, str, str]] = {sync_rules!r}",
            )
        write_file(dst, text)
        return dst

    def create_standard_repo(self) -> None:
        write_file(self.tmp / "src" / "auth.py", "def verify_session():\n    return True\n")
        write_file(
            self.tmp / "package.json",
            json.dumps({"name": "demo", "scripts": {"test": "pytest", "lint": "ruff check ."}}),
        )
        write_file(
            self.tmp / "README.md",
            "# Demo\n\nSee [Auth](docs/01-auth/session.md) and `src/auth.py`.\n",
        )
        write_file(
            self.tmp / "AGENTS.md",
            "# AGENTS.md — Demo\n\n"
            "- Verify: `npm run test` · `npm run lint`\n\n"
            "## Knowledge base index\n\n"
            "| Docs folder | Covers | Read when |\n"
            "|---|---|---|\n"
            "| `docs/00-how-to/` | Recipes | [How-To](docs/00-how-to/00-overview.md) |\n"
            "| `docs/01-auth/` | Auth | [Auth](docs/01-auth/00-overview.md) |\n",
        )
        write_file(
            self.tmp / "docs" / "00-how-to" / "00-overview.md",
            "# How-To\n\n- [Add Route](./add-route.md)\n",
        )
        write_file(
            self.tmp / "docs" / "00-how-to" / "add-route.md",
            "**Back:** [00-overview](./00-overview.md)\n\n# Add Route\n\nRun `npm run test`.\n",
        )
        write_file(
            self.tmp / "docs" / "01-auth" / "00-overview.md",
            "# Auth Overview\n\n<!-- AUTO-INDEX:START -->\n"
            "- [Session](./session.md)\n"
            "<!-- AUTO-INDEX:END -->\n",
        )
        write_file(
            self.tmp / "docs" / "01-auth" / "session.md",
            "---\n"
            "description: Session token verification\n"
            "universe: live\n"
            'covers: ["src/**/*.py"]\n'
            'symbols: ["verify_session"]\n'
            "---\n\n"
            "**Back:** [00-overview](./00-overview.md)\n\n"
            "# Session\n\nUses `src/auth.py`.\n",
        )

    def test_standard_repo_passes_strict(self) -> None:
        self.install_script(coverage_globs=["src/**/*.py"])
        self.create_standard_repo()
        res = run_check(self.tmp, "--strict")
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
        self.assertIn("OK —", res.stdout)

    def test_micro_repo_without_docs_dir_passes(self) -> None:
        self.install_script(coverage_globs=["src/*.py"])
        write_file(self.tmp / "src" / "cli.py", "def main():\n    pass\n")
        write_file(self.tmp / "README.md", "# Micro\n\nEntry: `src/cli.py`.\n")
        write_file(self.tmp / "AGENTS.md", "# AGENTS.md — Micro\n\nEntry: `src/cli.py`.\n")
        res = run_check(self.tmp, "--strict")
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)

    def test_extra_link_doc_readme_broken_path_and_anchor_fail(self) -> None:
        self.install_script(coverage_globs=["src/**/*.py"])
        self.create_standard_repo()
        write_file(
            self.tmp / "README.md",
            "# Demo\n\nMissing `src/ghost.py` and [bad](docs/01-auth/session.md#nope).\n",
        )
        res = run_check(self.tmp, "--strict", "--json")
        self.assertEqual(res.returncode, 1)
        payload = json.loads(res.stdout)
        checks = {err["check"] for err in payload["errors"]}
        self.assertIn("paths", checks)
        self.assertIn("anchors", checks)

    def test_manifest_command_missing_script_fails(self) -> None:
        self.install_script(coverage_globs=["src/**/*.py"])
        self.create_standard_repo()
        write_file(
            self.tmp / "docs" / "00-how-to" / "add-route.md",
            "**Back:** [00-overview](./00-overview.md)\n\n# Add Route\n\nRun `npm run nonexistent`.\n",
        )
        res = run_check(self.tmp, "--json")
        self.assertEqual(res.returncode, 1)
        payload = json.loads(res.stdout)
        self.assertEqual([e["check"] for e in payload["errors"]], ["commands"])

    def test_symbol_verification_catches_renamed_symbol(self) -> None:
        self.install_script(coverage_globs=["src/**/*.py"])
        self.create_standard_repo()
        write_file(self.tmp / "src" / "auth.py", "def verify_token_v2():\n    return True\n")
        res = run_check(self.tmp, "--json")
        self.assertEqual(res.returncode, 1)
        payload = json.loads(res.stdout)
        self.assertEqual(payload["errors"][0]["check"], "symbols")

    def test_diff_staleness_catches_unupdated_covered_doc(self) -> None:
        self.install_script(coverage_globs=["src/**/*.py"])
        self.create_standard_repo()
        run_git(self.tmp, "init")
        run_git(self.tmp, "config", "user.email", "test@example.com")
        run_git(self.tmp, "config", "user.name", "Test")
        run_git(self.tmp, "add", ".")
        run_git(self.tmp, "commit", "-m", "init")

        # Modify src/auth.py (keeping symbol intact) without updating docs/01-auth/session.md
        write_file(
            self.tmp / "src" / "auth.py",
            "def verify_session():\n    return False  # changed behavior\n",
        )
        res_stale = run_check(self.tmp, "--diff", "--json")
        self.assertEqual(res_stale.returncode, 1)
        payload = json.loads(res_stale.stdout)
        self.assertEqual([e["check"] for e in payload["errors"]], ["diff-sync"])

        # Now update the covered doc -> passes
        session_doc = self.tmp / "docs" / "01-auth" / "session.md"
        session_doc.write_text(
            session_doc.read_text(encoding="utf-8") + "\nUpdated note.\n", encoding="utf-8"
        )
        res_clean = run_check(self.tmp, "--diff", "--strict")
        self.assertEqual(res_clean.returncode, 0, res_clean.stderr + res_clean.stdout)

    def test_sync_overviews_updates_auto_index_block(self) -> None:
        self.install_script(coverage_globs=["src/**/*.py"])
        self.create_standard_repo()
        write_file(
            self.tmp / "docs" / "01-auth" / "00-overview.md",
            "# Auth Overview\n\n<!-- AUTO-INDEX:START -->\nstale\n<!-- AUTO-INDEX:END -->\n",
        )
        res = run_check(self.tmp, "--sync-overviews", "--strict")
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
        overview_text = (self.tmp / "docs" / "01-auth" / "00-overview.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("[Session](./session.md)", overview_text)
        self.assertIn("Session token verification", overview_text)
        self.assertIn("`live`", overview_text)

    def test_agents_and_doc_budget_warnings_in_strict(self) -> None:
        self.install_script(coverage_globs=["src/**/*.py"])
        self.create_standard_repo()
        # Push AGENTS.md past 80 lines
        agents = self.tmp / "AGENTS.md"
        agents.write_text(
            agents.read_text(encoding="utf-8") + ("\n- filler line\n" * 45),
            encoding="utf-8",
        )
        # Push session.md past 250 lines
        session = self.tmp / "docs" / "01-auth" / "session.md"
        session.write_text(
            session.read_text(encoding="utf-8")
            + "\n## Contents\n- [Session](#session)\n"
            + ("\nLine of detail.\n" * 130),
            encoding="utf-8",
        )
        res = run_check(self.tmp, "--strict", "--json")
        self.assertEqual(res.returncode, 0)
        payload = json.loads(res.stdout)
        warn_checks = {w["check"] for w in payload["warnings"]}
        self.assertIn("agents-budget", warn_checks)
        self.assertIn("doc-budget", warn_checks)

    def test_missing_both_docs_and_router_returns_exit_2(self) -> None:
        script = self.install_script(coverage_globs=[])
        res = run_check(self.tmp, script_path=script)
        self.assertEqual(res.returncode, 2)

    def test_makefile_targets_and_flags_handling(self) -> None:
        self.install_script(coverage_globs=["src/**/*.py"])
        self.create_standard_repo()
        write_file(self.tmp / "Makefile", "test:\n\tpytest\n\nlint:\n\truff check .\n")
        write_file(
            self.tmp / "docs" / "00-how-to" / "add-route.md",
            "**Back:** [00-overview](./00-overview.md)\n\n"
            "# Add Route\n\nRun `make test`, `make -C sub test`, or `make bogus`.\n",
        )
        res = run_check(self.tmp, "--json")
        self.assertEqual(res.returncode, 1)
        payload = json.loads(res.stdout)
        self.assertEqual(len(payload["errors"]), 1)
        self.assertEqual(payload["errors"][0]["check"], "commands")
        self.assertIn("bogus", payload["errors"][0]["message"])

    def test_invalid_universe_and_dead_covers_fail(self) -> None:
        self.install_script(coverage_globs=["src/**/*.py"])
        self.create_standard_repo()
        write_file(
            self.tmp / "docs" / "01-auth" / "session.md",
            "---\n"
            "description: Session token verification\n"
            "universe: active\n"
            'covers: ["src/missing/**"]\n'
            'symbols: ["verify_session"]\n'
            "---\n\n"
            "**Back:** [00-overview](./00-overview.md)\n\n"
            "# Session\n\nUses `src/auth.py`.\n",
        )
        res = run_check(self.tmp, "--json")
        self.assertEqual(res.returncode, 1)
        payload = json.loads(res.stdout)
        checks = {e["check"] for e in payload["errors"]}
        self.assertIn("frontmatter", checks)
        self.assertIn("covers", checks)

    def test_slash_required_extensions_avoid_prose_false_positives(self) -> None:
        self.install_script(coverage_globs=["src/**/*.py"])
        self.create_standard_repo()
        write_file(
            self.tmp / "docs" / "01-auth" / "session.md",
            "---\n"
            "description: Session token verification\n"
            "universe: live\n"
            'covers: ["src/**/*.py"]\n'
            'symbols: ["verify_session"]\n'
            "---\n\n"
            "**Back:** [00-overview](./00-overview.md)\n\n"
            "# Session\n\nUses `src/auth.py`; prose tokens `obj.m` and `df.r` are ignored.\n",
        )
        res = run_check(self.tmp, "--strict")
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)


    def test_coverage_requires_whole_path_token(self) -> None:
        self.install_script(coverage_globs=["src/**/*.py"])
        write_file(self.tmp / "src" / "auth.py", "def verify_session():\n    return True\n")
        write_file(
            self.tmp / "docs" / "01-auth" / "00-overview.md",
            "# Auth\n\n- [Session](./session.md)\n",
        )
        write_file(
            self.tmp / "docs" / "01-auth" / "session.md",
            "**Back:** [00-overview](./00-overview.md)\n\n"
            "# Session\n\nOnly `src/auth.py.bak` is mentioned here.\n",
        )
        write_file(
            self.tmp / "AGENTS.md",
            "# AGENTS.md — T\n\n"
            "| Docs folder | Covers | Read when |\n"
            "|---|---|---|\n"
            "| `docs/01-auth/` | Auth | [Auth](docs/01-auth/00-overview.md) |\n",
        )
        res = run_check(self.tmp, "--json")
        self.assertEqual(res.returncode, 1)
        payload = json.loads(res.stdout)
        self.assertEqual([e["check"] for e in payload["errors"]], ["coverage"])

    def test_whitespace_only_doc_touch_does_not_clear_staleness(self) -> None:
        self.install_script(coverage_globs=["src/**/*.py"])
        self.create_standard_repo()
        run_git(self.tmp, "init")
        run_git(self.tmp, "config", "user.email", "test@example.com")
        run_git(self.tmp, "config", "user.name", "Test")
        run_git(self.tmp, "add", ".")
        run_git(self.tmp, "commit", "-m", "init")

        write_file(self.tmp / "src" / "auth.py", "def verify_session():\n    return False\n")
        session_doc = self.tmp / "docs" / "01-auth" / "session.md"
        session_doc.write_text(session_doc.read_text(encoding="utf-8") + "\n\n", encoding="utf-8")

        res = run_check(self.tmp, "--diff", "--json")
        self.assertEqual(res.returncode, 1)
        payload = json.loads(res.stdout)
        diff_errors = [e for e in payload["errors"] if e["check"] == "diff-sync"]
        self.assertEqual(len(diff_errors), 1)
        self.assertIn("whitespace", diff_errors[0]["message"])

        session_doc.write_text(
            session_doc.read_text(encoding="utf-8") + "Documented behavior change.\n",
            encoding="utf-8",
        )
        res_clean = run_check(self.tmp, "--diff", "--strict")
        self.assertEqual(res_clean.returncode, 0, res_clean.stderr + res_clean.stdout)

    def test_folded_frontmatter_description_syncs_with_cache(self) -> None:
        self.install_script(coverage_globs=["src/**/*.py"])
        self.create_standard_repo()
        write_file(
            self.tmp / "docs" / "01-auth" / "session.md",
            "---\n"
            "description: >-\n"
            "  Session token verification\n"
            "  and rotation rules\n"
            "universe: live\n"
            'covers: ["src/**/*.py"]\n'
            'symbols: ["verify_session"]\n'
            "---\n\n"
            "**Back:** [00-overview](./00-overview.md)\n\n"
            "# Session\n\nUses `src/auth.py`.\n",
        )
        write_file(
            self.tmp / "docs" / "01-auth" / "00-overview.md",
            "# Auth Overview\n\n<!-- AUTO-INDEX:START -->\n<!-- AUTO-INDEX:END -->\n",
        )
        res = run_check(self.tmp, "--sync-overviews", "--strict")
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
        overview = (self.tmp / "docs" / "01-auth" / "00-overview.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("Session token verification and rotation rules", overview)


    def test_cargo_bin_and_go_run_targets_validated(self) -> None:
        self.install_script(coverage_globs=["src/**/*.py"])
        self.create_standard_repo()
        write_file(
            self.tmp / "Cargo.toml",
            '[package]\nname = "demo"\nversion = "0.1.0"\n\n'
            '[[bin]]\nname = "server"\npath = "src/main.rs"\n',
        )
        write_file(self.tmp / "go.mod", "module demo\n\ngo 1.23\n")
        write_file(self.tmp / "cmd" / "cli" / "main.go", "package main\n")
        write_file(
            self.tmp / "docs" / "00-how-to" / "add-route.md",
            "**Back:** [00-overview](./00-overview.md)\n\n"
            "# Add Route\n\n"
            "Run `cargo run --bin server` or `go run ./cmd/cli`, "
            "not `cargo run --bin ghost` or `go run ./cmd/missing`.\n",
        )
        res = run_check(self.tmp, "--json")
        self.assertEqual(res.returncode, 1)
        payload = json.loads(res.stdout)
        cmd_errors = [e for e in payload["errors"] if e["check"] == "commands"]
        msgs = " | ".join(e["message"] for e in cmd_errors)
        self.assertIn("ghost", msgs)
        self.assertIn("./cmd/missing", msgs)
        self.assertNotIn("server", msgs)


if __name__ == "__main__":
    unittest.main()
