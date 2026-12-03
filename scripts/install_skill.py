#!/usr/bin/env python3
"""Install the dooring-dev skill into an agent's discovery location.

Two installation shapes:

* directory agents (dsh, claude-code) get ``skills/dooring-dev/`` copied into
  their skills root;
* file agents (codex, cursor, windsurf, cline, copilot, gemini) get a marked
  block written into (or appended to) their instruction file.

The copy is literal: no network, no package manager, no shell. Existing marked
blocks are replaced in place, so re-running the command is safe.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "dooring-dev"
ADAPTERS = REPO_ROOT / "adapters"

BLOCK_START = "<!-- dooring-skill:start -->"
BLOCK_END = "<!-- dooring-skill:end -->"

# kind: "dir" copies the skill folder, "file" writes a marked block.
AGENTS: dict[str, dict[str, str]] = {
    "dsh": {"kind": "dir", "project": ".agents/skills", "user": "~/.agents/skills"},
    "claude-code": {"kind": "dir", "project": ".claude/skills", "user": "~/.claude/skills"},
    "codex": {"kind": "file", "project": "AGENTS.md", "user": "~/.codex/AGENTS.md", "source": "adapters/codex/AGENTS.md"},
    "cursor": {"kind": "file", "project": ".cursor/rules/dooring.mdc", "source": "adapters/cursor/dooring.mdc"},
    "windsurf": {"kind": "file", "project": ".windsurf/rules/dooring.md", "source": "adapters/windsurf/dooring.md"},
    "cline": {"kind": "file", "project": ".clinerules/dooring.md", "source": "adapters/cline/dooring.md"},
    "copilot": {"kind": "file", "project": ".github/copilot-instructions.md", "source": "adapters/copilot/copilot-instructions.md"},
    "gemini": {"kind": "file", "project": "GEMINI.md", "source": "adapters/gemini/GEMINI.md"},
}


def fail(message: str, detail: str = "") -> int:
    print(json.dumps({"ok": False, "error": message, "detail": detail}, ensure_ascii=False))
    return 2


def copy_skill(dst_root: Path, dry_run: bool) -> dict:
    target = dst_root / "dooring-dev"
    if not SKILL_DIR.is_dir():
        raise FileNotFoundError(f"skill directory missing: {SKILL_DIR}")
    if dry_run:
        return {"target": str(target), "action": "would-copy"}
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(
        SKILL_DIR,
        target,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    return {"target": str(target), "action": "copied"}


def marked_block(body: str) -> str:
    return f"{BLOCK_START}\n{body.rstrip()}\n{BLOCK_END}\n"


def split_frontmatter(text: str) -> tuple[str, str]:
    """Split a leading ``---`` frontmatter block from the rest of the file."""
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[: end + 5], text[end + 5 :]
    return "", text


def strip_frontmatter(text: str) -> str:
    return split_frontmatter(text)[1]


def upsert_block(target: Path, source: str, dry_run: bool) -> dict:
    """Write ``source`` as a marked block, keeping any frontmatter at the very top.

    Markdown-with-frontmatter files (Cursor ``.mdc``, Windsurf rules) require the
    ``---`` block to be the first bytes of the file, so it cannot live inside the
    managed block.
    """
    frontmatter, body = split_frontmatter(source)
    block = marked_block(body)

    current = target.read_text(encoding="utf-8") if target.exists() else ""
    if BLOCK_START in current and BLOCK_END in current:
        head, _, rest = current.partition(BLOCK_START)
        _, _, tail = rest.partition(BLOCK_END)
        updated = frontmatter + strip_frontmatter(head) + block + tail.lstrip("\n")
        action = "updated" if updated != current else "unchanged"
    else:
        head = strip_frontmatter(current)
        separator = ""
        if head and not head.endswith("\n"):
            separator = "\n\n"
        elif head and not head.endswith("\n\n"):
            separator = "\n"
        updated = frontmatter + head + separator + block
        action = "created" if not current else "appended"

    if dry_run:
        return {"target": str(target), "action": f"would-{action}"}
    if updated != current or not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(updated, encoding="utf-8")
    return {"target": str(target), "action": action}


def resolve_target(agent: str, scope: str, project: Path) -> Path:
    """Return the exact file or directory target for this agent and scope."""
    spec = AGENTS[agent]
    if scope == "user":
        if "user" not in spec:
            raise ValueError(f"agent '{agent}' has no user-scope location; use --scope project")
        base = Path(spec["user"]).expanduser()
    else:
        base = project.resolve() / spec["project"]

    if spec["kind"] == "dir":
        return base / "dooring-dev"
    return base


def install(agent: str, scope: str, project: Path, dry_run: bool) -> dict:
    spec = AGENTS[agent]
    target = resolve_target(agent, scope, project)

    if spec["kind"] == "dir":
        result = copy_skill(target.parent, dry_run)
    else:
        source = REPO_ROOT / spec["source"]
        if not source.is_file():
            raise FileNotFoundError(
                f"missing adapter {spec['source']}; run scripts/render_adapters.py first"
            )
        result = upsert_block(target, source.read_text(encoding="utf-8"), dry_run)

    result.update({"ok": True, "agent": agent, "scope": scope, "dry_run": dry_run})
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--agent", required=True, choices=sorted(AGENTS) + ["all"])
    parser.add_argument("--scope", default="project", choices=("project", "user"))
    parser.add_argument("--project", default=".", help="project root for --scope project")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    agents = sorted(AGENTS) if args.agent == "all" else [args.agent]
    results = []
    for agent in agents:
        try:
            results.append(install(agent, args.scope, Path(args.project), args.dry_run))
        except (ValueError, FileNotFoundError) as exc:
            if args.agent == "all":
                results.append({"ok": False, "agent": agent, "error": str(exc)})
            else:
                return fail(str(exc), agent)
    print(json.dumps(results if args.agent == "all" else results[0], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())