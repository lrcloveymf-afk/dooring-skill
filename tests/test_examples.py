"""Re-run the three walkthroughs in ``examples/`` so they cannot rot.

These tests intentionally go through the scripts exactly as the README says,
from the repository root, rather than calling internal functions.
"""

from __future__ import annotations

import json
from pathlib import Path

from conftest import ROOT, run_script

EXAMPLES = ROOT / "examples"


def _json(proc) -> dict:
    assert proc.stdout.strip(), proc.stderr
    return json.loads(proc.stdout)


def test_01_generated_page_validates() -> None:
    proc = run_script("validate_dsl.py", "--input", str(EXAMPLES / "01-generate-page" / "page.json"))
    payload = _json(proc)
    assert proc.returncode == 0, payload
    assert payload["ok"] is True
    assert payload["errors"] == []


def test_02_scaffolded_component_validates(work_dir: Path) -> None:
    materials = work_dir / "src" / "materials"
    proc = run_script(
        "scaffold_component.py",
        "--name",
        "CouponCard",
        "--category",
        "base",
        "--props",
        "title:text,amount:number@0-999,code:text",
        "--out",
        str(materials),
    )
    out = _json(proc)
    assert proc.returncode == 0, out
    component = materials / "base" / "CouponCard"
    for name in ("index.tsx", "index.less", "schema.ts", "template.ts"):
        assert (component / name).is_file(), name

    # The registration object ships with the scaffold; only the category import is
    # hand-written.
    (materials / "base" / "template.ts").write_text(
        'import CouponCard from "./CouponCard/template";\n'
        "const baseTemplate = [CouponCard];\n"
        'export default baseTemplate.map((v) => ({ ...v, category: "base" }));\n',
        encoding="utf-8",
    )

    check = run_script("validate_dsl.py", "--component", str(component))
    payload = _json(check)
    assert check.returncode == 0, payload
    assert payload["ok"] is True


def test_03_broken_page_reports_every_error_class() -> None:
    proc = run_script("validate_dsl.py", "--input", str(EXAMPLES / "03-repair-page" / "broken-page.json"))
    payload = _json(proc)
    assert proc.returncode == 1
    assert payload["ok"] is False
    codes = {error["code"] for error in payload["errors"]}
    assert codes == {
        "config-mismatch",
        "h-mismatch",
        "unknown-editable-type",
        "duplicate-point-i",
    }
    assert len(payload["errors"]) == 5


def test_03_repaired_page_validates() -> None:
    proc = run_script("validate_dsl.py", "--input", str(EXAMPLES / "03-repair-page" / "fixed-page.json"))
    payload = _json(proc)
    assert proc.returncode == 0, payload
    assert payload["ok"] is True