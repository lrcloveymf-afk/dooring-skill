"""Tests for scaffold_component.py."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from conftest import SCRIPTS, run_script

ARGS = [
    "--name", "CouponCard",
    "--category", "base",
    "--props", "title:text,radius:number@0-40,bgColor:color",
]


def run(*extra: str):
    return run_script("scaffold_component.py", *ARGS, *extra)


def test_creates_four_files(work_dir: Path) -> None:
    result = run("--out", str(work_dir))
    assert result.returncode == 0, result.stdout + result.stderr
    payload = json.loads(result.stdout)
    assert payload["ok"] is True
    target = work_dir / "base" / "CouponCard"
    assert (target / "index.tsx").is_file()
    assert (target / "index.less").is_file()
    assert (target / "schema.ts").is_file()
    template = (target / "template.ts").read_text(encoding="utf-8")
    assert 'type: "CouponCard"' in template
    assert "export default template;" in template
    assert len(payload["files"]) == 4


def test_index_has_istpl_branch(work_dir: Path) -> None:
    run("--out", str(work_dir))
    source = (work_dir / "base" / "CouponCard" / "index.tsx").read_text(encoding="utf-8")
    assert "isTpl" in source
    assert "export default CouponCard" in source


def test_interface_declares_one_field_per_prop(work_dir: Path) -> None:
    """`title, radius: any;` would be a TypeScript syntax error."""
    run("--out", str(work_dir))
    source = (work_dir / "base" / "CouponCard" / "index.tsx").read_text(encoding="utf-8")
    body = source.split("interface CouponCardProps {", 1)[1].split("}", 1)[0]
    declared = [line.strip() for line in body.splitlines() if line.strip().endswith(": any;")]
    assert declared == ["title: any;", "radius: any;", "bgColor: any;"]


def test_schema_keys_match_config(work_dir: Path) -> None:
    run("--out", str(work_dir))
    schema = (work_dir / "base" / "CouponCard" / "schema.ts").read_text(encoding="utf-8")
    for key in ("title", "radius", "bgColor"):
        assert f'key: "{key}"' in schema
        assert f"{key}:" in schema.split("config: {", 1)[1]


def test_numeric_range_is_emitted(work_dir: Path) -> None:
    run("--out", str(work_dir))
    schema = (work_dir / "base" / "CouponCard" / "schema.ts").read_text(encoding="utf-8")
    assert "range: [0,40]" in schema


def test_registration_snippet_printed(work_dir: Path) -> None:
    payload = json.loads(run("--out", str(work_dir)).stdout)
    assert 'type: "CouponCard"' in payload["registration"]
    assert payload["next_step"].startswith("python scripts/validate_dsl.py --component")


def test_rejects_snake_case_name(work_dir: Path) -> None:
    result = run_script(
        "scaffold_component.py", "--name", "coupon_card", "--category", "base", "--props", "title:text", "--out", str(work_dir)
    )
    assert result.returncode == 1
    assert json.loads(result.stdout)["error"] == "bad-name"


def test_rejects_upstream_type_name(work_dir: Path) -> None:
    result = run_script(
        "scaffold_component.py", "--name", "Carousel", "--category", "base", "--props", "title:text", "--out", str(work_dir)
    )
    assert result.returncode == 1
    assert json.loads(result.stdout)["error"] == "name-collision"


def test_rejects_unknown_control(work_dir: Path) -> None:
    result = run_script(
        "scaffold_component.py", "--name", "CouponCard", "--category", "base", "--props", "title:slider", "--out", str(work_dir)
    )
    assert result.returncode == 1
    assert json.loads(result.stdout)["error"] == "bad-props"


def test_refuses_existing_directory_without_force(work_dir: Path) -> None:
    run("--out", str(work_dir))
    again = run("--out", str(work_dir))
    assert again.returncode == 1
    assert json.loads(again.stdout)["error"] == "exists"


def test_force_overwrites(work_dir: Path) -> None:
    run("--out", str(work_dir))
    again = run("--out", str(work_dir), "--force")
    assert again.returncode == 0


def test_bad_range_is_rejected(work_dir: Path) -> None:
    result = run_script(
        "scaffold_component.py",
        "--name", "CouponCard",
        "--category", "base",
        "--props", "radius:number@40-0",
        "--out", str(work_dir),
    )
    assert result.returncode == 1
    assert json.loads(result.stdout)["error"] == "bad-props"


def test_missing_required_flag_is_usage_error() -> None:
    result = run_script("scaffold_component.py", "--name", "CouponCard", "--category", "base")
    assert result.returncode == 2


def test_scripts_directory_is_where_we_think() -> None:
    assert (SCRIPTS / "scaffold_component.py").is_file()