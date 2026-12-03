"""Tests for the agent adapter layer (adapters/ and scripts/render_adapters.py)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RENDER = ROOT / "scripts" / "render_adapters.py"

ADAPTER_FILES = [
    "AGENTS.md",
    "adapters/codex/AGENTS.md",
    "adapters/cursor/dooring.mdc",
    "adapters/windsurf/dooring.md",
    "adapters/cline/dooring.md",
    "adapters/copilot/copilot-instructions.md",
    "adapters/gemini/GEMINI.md",
]

CONTRACT_PHRASES = [
    "15 editor types",
    "editableEl",
    "validate_dsl.py",
    "src/materials",
    "Upstream is GPL-3.0",
]


def run_render(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(RENDER), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def test_adapters_match_template() -> None:
    result = run_render("--check")
    assert result.returncode == 0, result.stdout + result.stderr


def test_every_adapter_carries_the_hard_rules() -> None:
    for rel in ADAPTER_FILES:
        text = (ROOT / rel).read_text(encoding="utf-8")
        for phrase in CONTRACT_PHRASES:
            assert phrase in text, f"{rel} is missing {phrase!r}"
        assert "{{SKILL_DIR}}" not in text, f"{rel} has an unrendered placeholder"
        assert "skills/dooring-dev/SKILL.md" in text


def test_cursor_rule_has_frontmatter_first() -> None:
    text = (ROOT / "adapters/cursor/dooring.mdc").read_text(encoding="utf-8")
    assert text.startswith("---\n")
    assert "globs:" in text
    assert "alwaysApply: false" in text


def test_windsurf_rule_is_model_decision() -> None:
    text = (ROOT / "adapters/windsurf/dooring.md").read_text(encoding="utf-8")
    assert text.startswith("---\n")
    assert "trigger: model_decision" in text


def test_root_agents_md_is_a_standalone_entry_point() -> None:
    text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert text.lstrip().startswith("<!--")
    assert "# dooring-dev" in text
    # A standalone reader must be able to run the validator without the skill loader.
    assert "python skills/dooring-dev/scripts/validate_dsl.py" in text