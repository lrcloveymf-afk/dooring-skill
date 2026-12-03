"""Tests for validate_dsl.py: page mode, component mode, and the --schema cross-check."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

SCHEMA = Path(__file__).resolve().parents[1] / "skills" / "dooring-dev" / "references" / "dooring-dsl.schema.json"


def load_example(examples_dir: Path, name: str) -> dict:
    return json.loads((examples_dir / name).read_text(encoding="utf-8"))


def write(work_dir: Path, document) -> Path:
    path = work_dir / "page.json"
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def payload_of(result) -> dict:
    return json.loads(result.stdout)


def codes_of(result) -> set[str]:
    return {entry["code"] for entry in payload_of(result)["errors"]}


def warnings_of(result) -> set[str]:
    return {entry["code"] for entry in payload_of(result)["warnings"]}


# --- page mode: happy path --------------------------------------------------


@pytest.mark.parametrize("name", ["01-text.json", "02-image.json", "03-carousel.json", "04-form.json", "05-chart.json"])
def test_shipped_examples_pass(script_runner, examples_dir: Path, name: str) -> None:
    result = script_runner("validate_dsl.py", "--input", str(examples_dir / name))
    assert result.returncode == 0, result.stdout + result.stderr
    payload = payload_of(result)
    assert payload["ok"] is True
    assert payload["errors"] == []


def test_ok_payload_shape(script_runner, examples_dir: Path) -> None:
    result = script_runner("validate_dsl.py", "--input", str(examples_dir / "01-text.json"))
    payload = payload_of(result)
    assert set(payload) == {"ok", "errors", "warnings"}


# --- page mode: refusals ----------------------------------------------------


def test_missing_input_flag_is_usage_error(script_runner) -> None:
    result = script_runner("validate_dsl.py")
    assert result.returncode == 2


def test_not_a_json_object(script_runner, work_dir: Path) -> None:
    path = work_dir / "page.json"
    path.write_text("[]", encoding="utf-8")
    result = script_runner("validate_dsl.py", "--input", str(path))
    assert result.returncode == 1
    assert "not-object" in codes_of(result)


def test_unknown_top_level_key(script_runner, examples_dir: Path, work_dir: Path) -> None:
    document = load_example(examples_dir, "01-text.json")
    document["surprise"] = True
    result = script_runner("validate_dsl.py", "--input", str(write(work_dir, document)))
    assert result.returncode == 1
    assert "unknown-top-level-key" in codes_of(result)


def test_unknown_category(script_runner, examples_dir: Path, work_dir: Path) -> None:
    document = load_example(examples_dir, "01-text.json")
    document["tpl"][0]["item"]["category"] = "visible"
    result = script_runner("validate_dsl.py", "--input", str(write(work_dir, document)))
    assert result.returncode == 1
    assert "invalid-category" in codes_of(result)


def test_unknown_editable_type(script_runner, examples_dir: Path, work_dir: Path) -> None:
    document = load_example(examples_dir, "01-text.json")
    document["tpl"][0]["item"]["editableEl"][0]["type"] = "FileList"
    result = script_runner("validate_dsl.py", "--input", str(write(work_dir, document)))
    assert result.returncode == 1
    assert "unknown-editable-type" in codes_of(result)


def test_config_editable_key_mismatch(script_runner, examples_dir: Path, work_dir: Path) -> None:
    document = load_example(examples_dir, "01-text.json")
    document["tpl"][0]["item"]["config"]["orphan"] = "x"
    result = script_runner("validate_dsl.py", "--input", str(write(work_dir, document)))
    assert result.returncode == 1
    assert "config-mismatch" in codes_of(result)


def test_value_shape_mismatch(script_runner, examples_dir: Path, work_dir: Path) -> None:
    document = load_example(examples_dir, "01-text.json")
    node = document["tpl"][0]["item"]
    for entry in node["editableEl"]:
        if entry["key"] == "fontSize":
            entry["type"] = "Text"
            break
    node["config"]["fontSize"] = ["not", "a", "number"]
    result = script_runner("validate_dsl.py", "--input", str(write(work_dir, document)))
    assert result.returncode == 1
    assert "value-shape-mismatch" in codes_of(result)


def test_duplicate_id(script_runner, examples_dir: Path, work_dir: Path) -> None:
    document = load_example(examples_dir, "01-text.json")
    clone = copy.deepcopy(document["tpl"][0])
    document["tpl"].append(clone)
    result = script_runner("validate_dsl.py", "--input", str(write(work_dir, document)))
    assert result.returncode == 1
    assert "duplicate-id" in codes_of(result)


def test_h_mismatch_between_item_and_point(script_runner, examples_dir: Path, work_dir: Path) -> None:
    document = load_example(examples_dir, "01-text.json")
    document["tpl"][0]["point"]["h"] += 8
    result = script_runner("validate_dsl.py", "--input", str(write(work_dir, document)))
    assert result.returncode == 1
    assert "h-mismatch" in codes_of(result)


def test_bad_status(script_runner, examples_dir: Path, work_dir: Path) -> None:
    document = load_example(examples_dir, "01-text.json")
    document["tpl"][0]["status"] = "visible"
    result = script_runner("validate_dsl.py", "--input", str(write(work_dir, document)))
    assert result.returncode == 1
    assert "invalid-status" in codes_of(result)


def test_negative_grid_position(script_runner, examples_dir: Path, work_dir: Path) -> None:
    document = load_example(examples_dir, "01-text.json")
    document["tpl"][0]["point"]["x"] = -1
    result = script_runner("validate_dsl.py", "--input", str(write(work_dir, document)))
    assert result.returncode == 1
    assert "bad-coordinate" in codes_of(result)


# --- page mode: --schema ----------------------------------------------------


def test_schema_flag_passes_shipped_examples(script_runner, examples_dir: Path, work_dir: Path, has_jsonschema: bool) -> None:
    if not has_jsonschema:
        pytest.skip("jsonschema is not installed")
    for name in ("01-text.json", "04-form.json"):
        result = script_runner("validate_dsl.py", "--input", str(examples_dir / name), "--schema")
        assert result.returncode == 0, result.stdout


def test_schema_flag_rejects_string_bgimage(script_runner, examples_dir: Path, work_dir: Path, has_jsonschema: bool) -> None:
    if not has_jsonschema:
        pytest.skip("jsonschema is not installed")
    document = load_example(examples_dir, "01-text.json")
    document["pageConfig"]["bgImage"] = "https://example.com/a.png"
    result = script_runner("validate_dsl.py", "--input", str(write(work_dir, document)), "--schema")
    assert result.returncode == 1
    assert "schema-violation" in codes_of(result)


# --- component mode ---------------------------------------------------------


def scaffold(work_dir: Path, *extra: str):
    out = work_dir / "materials"
    result = __import__("subprocess").run(
        [
            __import__("sys").executable,
            str(Path(__file__).resolve().parents[1] / "skills" / "dooring-dev" / "scripts" / "scaffold_component.py"),
            "--name",
            "CouponCard",
            "--category",
            "base",
            "--props",
            "title:text,radius:number@0-40",
            "--out",
            str(out),
            *extra,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return out / "base" / "CouponCard", result


def test_component_without_registration_fails(script_runner, work_dir: Path) -> None:
    directory, scaffolded = scaffold(work_dir)
    assert scaffolded.returncode == 0, scaffolded.stdout
    (directory / "template.ts").unlink()
    result = script_runner("validate_dsl.py", "--component", str(directory))
    assert result.returncode == 1
    assert "missing-file" in codes_of(result)


def test_upstream_mode_accepts_internal_config_key(script_runner, work_dir: Path) -> None:
    directory, scaffolded = scaffold(work_dir)
    assert scaffolded.returncode == 0, scaffolded.stdout
    schema = (directory / "schema.ts").read_text(encoding="utf-8")
    schema = schema.replace(
        "  config: {", '  config: {\n    internalOnly: "panel does not edit this",'
    )
    (directory / "schema.ts").write_text(schema, encoding="utf-8")

    strict = script_runner("validate_dsl.py", "--component", str(directory))
    assert strict.returncode == 1
    assert "editdata-config-mismatch" in codes_of(strict)

    lenient = script_runner("validate_dsl.py", "--component", str(directory), "--upstream")
    assert lenient.returncode == 0, lenient.stdout
    assert "editdata-config-mismatch" in warnings_of(lenient)


def test_select_without_range_is_rejected(script_runner, work_dir: Path) -> None:
    directory, scaffolded = scaffold(work_dir)
    assert scaffolded.returncode == 0, scaffolded.stdout
    (directory / "schema.ts").write_text(
        'export const schema = {\n'
        "  editData: [{ key: \"mode\", name: \"模式\", type: \"Select\" }],\n"
        '  config: { mode: "a" },\n'
        "};\n",
        encoding="utf-8",
    )
    result = script_runner("validate_dsl.py", "--component", str(directory))
    assert result.returncode == 1
    assert "value-shape-mismatch" in codes_of(result)


def test_component_with_registration_passes(script_runner, work_dir: Path) -> None:
    directory, scaffolded = scaffold(work_dir)
    assert scaffolded.returncode == 0
    (directory.parent / "template.ts").write_text(
        'export default [{ type: "CouponCard", h: 40, displayName: "优惠券" }];\n', encoding="utf-8"
    )
    result = script_runner("validate_dsl.py", "--component", str(directory))
    assert result.returncode == 0, result.stdout


def test_component_editdata_config_mismatch(script_runner, work_dir: Path) -> None:
    directory, scaffolded = scaffold(work_dir)
    assert scaffolded.returncode == 0
    (directory.parent / "template.ts").write_text('export default [{ type: "CouponCard", h: 40 }];\n', encoding="utf-8")
    schema = (directory / "schema.ts").read_text(encoding="utf-8")
    (directory / "schema.ts").write_text(schema.replace('title: "示例文本",', 'title: "示例文本", ghost: 1,'), encoding="utf-8")
    result = script_runner("validate_dsl.py", "--component", str(directory))
    assert result.returncode == 1
    assert "editdata-config-mismatch" in codes_of(result)


def test_component_name_collides_with_upstream(script_runner, work_dir: Path) -> None:
    target = work_dir / "base" / "Carousel"
    target.mkdir(parents=True)
    (target / "index.tsx").write_text("export default () => null;\n", encoding="utf-8")
    (target / "schema.ts").write_text("export const schema = {};\n", encoding="utf-8")
    result = script_runner("validate_dsl.py", "--component", str(target))
    assert result.returncode == 1
    assert "type-collision" in codes_of(result)


def test_component_missing_istpl_warns(script_runner, work_dir: Path) -> None:
    directory, scaffolded = scaffold(work_dir)
    assert scaffolded.returncode == 0
    (directory.parent / "template.ts").write_text('export default [{ type: "CouponCard", h: 40 }];\n', encoding="utf-8")
    (directory / "index.tsx").write_text("export default () => null;\n", encoding="utf-8")
    result = script_runner("validate_dsl.py", "--component", str(directory))
    assert result.returncode == 0
    assert "missing-istpl" in {entry["code"] for entry in payload_of(result)["warnings"]}