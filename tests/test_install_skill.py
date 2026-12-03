"""Tests for scripts/install_skill.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "scripts" / "install_skill.py"


def install(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(INSTALL), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def install_json(*args: str) -> dict:
    result = install(*args)
    assert result.returncode == 0, result.stdout + result.stderr
    return json.loads(result.stdout)


def test_dsh_project_install_copies_the_skill(work_dir: Path) -> None:
    payload = install_json("--agent", "dsh", "--project", str(work_dir))
    assert payload["action"] == "copied"
    target = work_dir / ".agents" / "skills" / "dooring-dev"
    assert (target / "SKILL.md").is_file()
    assert (target / "scripts" / "validate_dsl.py").is_file()
    assert (target / "references" / "dooring-dsl.schema.json").is_file()


def test_dry_run_writes_nothing(work_dir: Path) -> None:
    payload = install_json("--agent", "dsh", "--project", str(work_dir), "--dry-run")
    assert payload["action"] == "would-copy"
    assert not (work_dir / ".agents").exists()


def test_cursor_rule_keeps_frontmatter_on_the_first_line(work_dir: Path) -> None:
    install_json("--agent", "cursor", "--project", str(work_dir))
    text = (work_dir / ".cursor" / "rules" / "dooring.mdc").read_text(encoding="utf-8")
    assert text.startswith("---\n")
    assert "<!-- dooring-skill:start -->" in text
    assert "<!-- dooring-skill:end -->" in text


def test_repeat_install_is_idempotent(work_dir: Path) -> None:
    install_json("--agent", "copilot", "--project", str(work_dir))
    second = install_json("--agent", "copilot", "--project", str(work_dir))
    assert second["action"] == "unchanged"
    text = (work_dir / ".github" / "copilot-instructions.md").read_text(encoding="utf-8")
    assert text.count("<!-- dooring-skill:start -->") == 1


def test_existing_instructions_are_preserved(work_dir: Path) -> None:
    target = work_dir / "AGENTS.md"
    target.write_text("# Team rules\n\nUse pnpm.\n", encoding="utf-8")
    install_json("--agent", "codex", "--project", str(work_dir))
    text = target.read_text(encoding="utf-8")
    assert "# Team rules" in text
    assert "Use pnpm." in text
    assert text.count("<!-- dooring-skill:start -->") == 1


def test_user_scope_reports_a_home_location(work_dir: Path) -> None:
    payload = install_json("--agent", "dsh", "--scope", "user", "--dry-run")
    target = payload["target"]
    assert "skills" in target and "dooring-dev" in target


def test_cursor_has_no_user_scope_and_fails_closed() -> None:
    result = install("--agent", "cursor", "--scope", "user", "--dry-run")
    assert result.returncode == 2