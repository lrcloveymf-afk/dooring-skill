#!/usr/bin/env python3
"""Validate a h5-Dooring page JSON document or a custom component package.

The contract has two layers:

* layer A - the JSON Schema (``references/dooring-dsl.schema.json``), checked by
  ``--schema`` and by the structural rules below;
* layer B - cross-field rules JSON Schema cannot express (``config`` key set equals
  ``editableEl`` key set, value shape per control type, unique ids, ``item.h`` vs
  ``point.h``). Those live here.

Output is a single JSON object on stdout::

    {"ok": true, "errors": [], "warnings": []}

Exit codes: 0 ok, 1 validation errors, 2 bad usage or missing dependency.

Usage::

    python validate_dsl.py --input page.json [--schema]
    python validate_dsl.py --component src/materials/base/CouponCard/
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

# --- contract constants -----------------------------------------------------

EDITABLE_TYPES = (
    "Text",
    "TextArea",
    "RichText",
    "Number",
    "Color",
    "Select",
    "Radio",
    "Switch",
    "MutiText",
    "Upload",
    "DataList",
    "CardPicker",
    "Table",
    "Pos",
    "FormItems",
)

CATEGORIES = ("base", "media", "visual", "shop")

#: Every component ``type`` that already exists upstream. A custom component must not
#: reuse one of these names: ``List`` and ``Tab`` are already duplicated between
#: ``base`` and ``shop`` and a third definition would lose to load order.
UPSTREAM_TYPES = (
    "Area",
    "Audio",
    "Calendar",
    "CardLabel",
    "Carousel",
    "Chart",
    "Coupons",
    "Form",
    "Header",
    "Icon",
    "Image",
    "Line",
    "List",
    "LongText",
    "Map",
    "Notice",
    "Pie",
    "Qrcode",
    "RichText",
    "Tab",
    "Text",
    "Video",
    "WhiteTpl",
    "XProgress",
    "ZhuanLan",
)

FORM_CONTROL_TYPES = (
    "MyTextTip",
    "TextArea",
    "Text",
    "Number",
    "MyRadio",
    "MySelect",
    "MyCheckbox",
    "Date",
)

NODE_FIELDS = {"id", "item", "point", "status"}
ITEM_FIELDS = {"type", "config", "h", "editableEl", "category"}
POINT_FIELDS = {"i", "x", "y", "w", "h", "isBounded"}
ROOT_FIELDS = {"pageConfig", "tpl"}

CJK_RE = re.compile(r"[\u4e00-\u9fff]")

# --- diagnostics ------------------------------------------------------------


class Report:
    """Collects errors and warnings with dotted JSON paths."""

    def __init__(self) -> None:
        self.errors: list[dict[str, str]] = []
        self.warnings: list[dict[str, str]] = []

    def error(self, path: str, code: str, message: str) -> None:
        self.errors.append({"path": path, "code": code, "message": message})

    def warning(self, path: str, code: str, message: str) -> None:
        self.warnings.append({"path": path, "code": code, "message": message})

    def as_dict(self) -> dict[str, Any]:
        return {"ok": not self.errors, "errors": self.errors, "warnings": self.warnings}


def emit(report: Report) -> int:
    payload = report.as_dict()
    sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    return 0 if payload["ok"] else 1


# --- value shape rules ------------------------------------------------------

UPLOAD_STATUSES = ("done",)


def is_upload_item(value: Any) -> bool:
    return (
        isinstance(value, dict)
        and isinstance(value.get("uid"), str)
        and isinstance(value.get("name"), str)
        and value.get("status") in UPLOAD_STATUSES
        and isinstance(value.get("url"), str)
    )


def is_upload_list(value: Any) -> bool:
    return (
        isinstance(value, list)
        and len(value) >= 1
        and all(is_upload_item(item) for item in value)
    )


def is_number_pair(value: Any) -> bool:
    return (
        isinstance(value, list)
        and len(value) == 2
        and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in value)
    )


def is_table_rows(value: Any) -> bool:
    return isinstance(value, list) and all(
        isinstance(row, dict)
        and isinstance(row.get("name"), str)
        and isinstance(row.get("value"), (int, float))
        and not isinstance(row.get("value"), bool)
        for row in value
    )


def is_data_list(value: Any) -> bool:
    if not isinstance(value, list):
        return False
    for item in value:
        if not isinstance(item, dict):
            return False
        if not isinstance(item.get("id"), str) or not isinstance(item.get("title"), str):
            return False
        if "imgUrl" in item and not is_upload_list(item["imgUrl"]):
            return False
    return True


def is_form_items(value: Any) -> bool:
    if not isinstance(value, list):
        return False
    for item in value:
        if not isinstance(item, dict):
            return False
        if not isinstance(item.get("id"), str) or not isinstance(item.get("label"), str):
            return False
        if item.get("type") not in FORM_CONTROL_TYPES:
            return False
        if item.get("type") in ("MyRadio", "MySelect", "MyCheckbox"):
            options = item.get("options")
            if not isinstance(options, list) or not options:
                return False
    return True


def is_option_list(value: Any) -> bool:
    return (
        isinstance(value, list)
        and len(value) >= 1
        and all(
            isinstance(opt, dict) and "label" in opt and "value" in opt for opt in value
        )
    )


def value_matches(edit_type: str, value: Any) -> bool:
    """Return True when ``value`` has the shape this control type stores."""
    if edit_type in ("Text", "TextArea", "RichText", "Color", "Select", "Radio", "CardPicker"):
        return isinstance(value, str)
    if edit_type == "Number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if edit_type == "Switch":
        return isinstance(value, bool)
    if edit_type == "MutiText":
        return isinstance(value, list) and all(isinstance(v, str) for v in value)
    if edit_type == "Upload":
        return is_upload_list(value)
    if edit_type == "DataList":
        return is_data_list(value)
    if edit_type == "Table":
        return is_table_rows(value)
    if edit_type == "Pos":
        return is_number_pair(value)
    if edit_type == "FormItems":
        return is_form_items(value)
    return False


# --- page validation --------------------------------------------------------


def validate_page(document: Any, report: Report) -> None:
    if not isinstance(document, dict):
        report.error("$", "not-object", "the page document must be a JSON object")
        return

    for key in sorted(set(document) - ROOT_FIELDS):
        report.error(f"$.{key}", "unknown-top-level-key", f"unknown top-level key '{key}'")

    if "pageConfig" not in document:
        report.error("$.pageConfig", "missing-field", "missing required key 'pageConfig'")
    elif not isinstance(document["pageConfig"], dict):
        report.error("$.pageConfig", "not-object", "'pageConfig' must be an object")
    else:
        validate_page_config(document["pageConfig"], report)

    tpl = document.get("tpl")
    if tpl is None:
        report.error("$.tpl", "missing-field", "missing required key 'tpl'")
        return
    if not isinstance(tpl, list):
        report.error("$.tpl", "not-array", "'tpl' must be an array of nodes")
        return
    if not tpl:
        report.warning("$.tpl", "empty-page", "the page has no nodes")

    seen_ids: dict[str, int] = {}
    seen_points: dict[str, int] = {}
    for index, node in enumerate(tpl):
        validate_node(node, f"$.tpl[{index}]", report)
        if not isinstance(node, dict):
            continue
        node_id = node.get("id")
        if isinstance(node_id, str):
            if node_id in seen_ids:
                report.error(
                    f"$.tpl[{index}].id",
                    "duplicate-id",
                    f"id '{node_id}' is already used by $.tpl[{seen_ids[node_id]}]",
                )
            else:
                seen_ids[node_id] = index
        point = node.get("point")
        if isinstance(point, dict) and isinstance(point.get("i"), str):
            point_id = point["i"]
            if point_id in seen_points:
                report.error(
                    f"$.tpl[{index}].point.i",
                    "duplicate-point-i",
                    f"point.i '{point_id}' is already used by $.tpl[{seen_points[point_id]}]",
                )
            else:
                seen_points[point_id] = index


def validate_page_config(config: dict[str, Any], report: Report) -> None:
    if "title" in config and not isinstance(config["title"], str):
        report.error("$.pageConfig.title", "value-type-mismatch", "'title' must be a string")
    if "bgColor" in config and not isinstance(config["bgColor"], str):
        report.error(
            "$.pageConfig.bgColor", "value-type-mismatch", "'bgColor' must be a CSS color string"
        )
    if "bgImage" in config:
        bg_image = config["bgImage"]
        if isinstance(bg_image, str):
            report.error(
                "$.pageConfig.bgImage",
                "value-shape-mismatch",
                "'bgImage' must be an Upload array, not a bare string",
            )
        elif not is_upload_list(bg_image):
            report.error(
                "$.pageConfig.bgImage",
                "value-shape-mismatch",
                "'bgImage' must be a one-item Upload array",
            )
        elif len(bg_image) != 1:
            report.error(
                "$.pageConfig.bgImage",
                "value-shape-mismatch",
                "'bgImage' must contain exactly one item",
            )
    known = {"title", "bgColor", "bgImage", "status"}
    for key in sorted(set(config) - known):
        report.warning(
            f"$.pageConfig.{key}", "unknown-field", f"'pageConfig.{key}' is not in the documented contract"
        )


def validate_node(node: Any, path: str, report: Report) -> None:
    if not isinstance(node, dict):
        report.error(path, "not-object", "each tpl entry must be an object")
        return

    for key in sorted(NODE_FIELDS - set(node)):
        report.error(f"{path}.{key}", "missing-field", f"missing required key '{key}'")
    for key in sorted(set(node) - NODE_FIELDS):
        report.warning(f"{path}.{key}", "unknown-field", f"unknown node key '{key}'")

    if node.get("status") != "inToCanvas":
        report.error(
            f"{path}.status",
            "invalid-status",
            "status must be 'inToCanvas' (the only value the editor writes)",
        )

    item = node.get("item")
    point = node.get("point")
    if not isinstance(item, dict):
        report.error(f"{path}.item", "not-object", "'item' must be an object")
        item = None
    if not isinstance(point, dict):
        report.error(f"{path}.point", "not-object", "'point' must be an object")
        point = None

    if item is not None:
        validate_item(item, f"{path}.item", report)
    if point is not None:
        validate_point(point, f"{path}.point", report)

    if item is not None and point is not None:
        item_h = item.get("h")
        point_h = point.get("h")
        if isinstance(item_h, (int, float)) and isinstance(point_h, (int, float)):
            if item_h != point_h:
                report.error(
                    f"{path}.item.h",
                    "h-mismatch",
                    f"item.h ({item_h}) must equal point.h ({point_h})",
                )


def validate_point(point: dict[str, Any], path: str, report: Report) -> None:
    for key in sorted(POINT_FIELDS - set(point)):
        report.error(f"{path}.{key}", "missing-field", f"missing required key '{key}'")
    for key in sorted(set(point) - POINT_FIELDS):
        report.warning(f"{path}.{key}", "unknown-field", f"unknown point key '{key}'")

    for key in ("x", "y", "w", "h"):
        value = point.get(key)
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            report.error(f"{path}.{key}", "value-type-mismatch", f"'{key}' must be a number")
            continue
        if value < 0:
            report.error(f"{path}.{key}", "bad-coordinate", f"'{key}' must not be negative")
    for key in ("x", "y", "w", "h"):
        value = point.get(key)
        if isinstance(value, (int, float)) and not isinstance(value, bool) and value != int(value):
            report.warning(f"{path}.{key}", "fractional-grid", f"'{key}' should be an integer grid unit")

    x = point.get("x")
    w = point.get("w")
    if isinstance(x, (int, float)) and isinstance(w, (int, float)):
        if x > 23:
            report.error(f"{path}.x", "bad-coordinate", "x must be within 0..23 on a 24-column grid")
        if not 1 <= w <= 24:
            report.error(f"{path}.w", "bad-coordinate", "w must be within 1..24")
        if x + w > 24:
            report.warning(
                f"{path}.w",
                "column-overflow",
                f"x + w = {x + w} exceeds the 24-column grid",
            )

    h = point.get("h")
    if isinstance(h, (int, float)) and h <= 0:
        report.error(f"{path}.h", "h-not-positive", "h must be greater than zero")

    if not isinstance(point.get("isBounded"), bool):
        report.error(f"{path}.isBounded", "value-type-mismatch", "'isBounded' must be a boolean")


def validate_item(item: dict[str, Any], path: str, report: Report) -> None:
    for key in sorted(ITEM_FIELDS - set(item)):
        report.error(f"{path}.{key}", "missing-field", f"missing required key '{key}'")
    for key in sorted(set(item) - ITEM_FIELDS):
        report.warning(f"{path}.{key}", "unknown-field", f"unknown item key '{key}'")

    component_type = item.get("type")
    if not isinstance(component_type, str) or not component_type:
        report.error(f"{path}.type", "value-type-mismatch", "'type' must be a non-empty string")
    elif component_type not in UPSTREAM_TYPES:
        report.warning(
            f"{path}.type",
            "unknown-component-type",
            f"'{component_type}' is not one of the 25 upstream component types; "
            "custom components are fine but the editor only renders registered types",
        )

    category = item.get("category")
    if category not in CATEGORIES:
        report.error(
            f"{path}.category",
            "invalid-category",
            "category must be one of base|media|visual|shop ('visible' is an upstream typo)",
        )

    h = item.get("h")
    if not isinstance(h, (int, float)) or isinstance(h, bool):
        report.error(f"{path}.h", "value-type-mismatch", "'h' must be a number")

    config = item.get("config")
    if not isinstance(config, dict):
        report.error(f"{path}.config", "not-object", "'config' must be an object")
        config = None

    editable = item.get("editableEl")
    if not isinstance(editable, list):
        report.error(
            f"{path}.editableEl", "not-array", "'editableEl' must be a non-empty array"
        )
        editable = None
    elif not editable:
        report.error(f"{path}.editableEl", "editable-el-empty", "at least one editable field is required")
        editable = None

    if editable is not None:
        declared: list[str] = []
        for index, entry in enumerate(editable):
            entry_path = f"{path}.editableEl[{index}]"
            if not isinstance(entry, dict):
                report.error(entry_path, "not-object", "each editableEl entry must be an object")
                continue
            key = entry.get("key")
            if not isinstance(key, str) or not key:
                report.error(f"{entry_path}.key", "missing-field", "each entry needs a string 'key'")
                continue
            declared.append(key)
            if not isinstance(entry.get("name"), str) or not entry.get("name"):
                report.error(f"{entry_path}.name", "missing-field", "each entry needs a string 'name'")
            elif not CJK_RE.search(entry["name"]):
                report.warning(
                    f"{entry_path}.name",
                    "label-not-chinese",
                    "panel labels are Chinese in the upstream editor",
                )
            edit_type = entry.get("type")
            if edit_type not in EDITABLE_TYPES:
                report.error(
                    f"{entry_path}.type",
                    "unknown-editable-type",
                    f"'{edit_type}' is not one of the 15 control types; "
                    "FileList/InteractionData exist only in enterprise builds",
                )
            if "range" in entry:
                rng = entry["range"]
                if edit_type in ("Select", "Radio"):
                    if not isinstance(rng, list) or not rng:
                        report.error(
                            f"{entry_path}.range",
                            "value-shape-mismatch",
                            f"'{edit_type}' range must be a non-empty list of {{key, text}}",
                        )
                    else:
                        for index, option in enumerate(rng):
                            if not isinstance(option, dict):
                                report.error(
                                    f"{entry_path}.range[{index}]",
                                    "value-shape-mismatch",
                                    "range option must be an object with key and text",
                                )
                            elif not isinstance(option.get("key"), (str, int, float)) or isinstance(
                                option.get("key"), bool
                            ):
                                report.error(
                                    f"{entry_path}.range[{index}].key",
                                    "missing-field",
                                    "range option needs a key",
                                )
                            elif not isinstance(option.get("text"), str) or not option["text"]:
                                report.error(
                                    f"{entry_path}.range[{index}].text",
                                    "missing-field",
                                    "range option needs a text label",
                                )
                elif (
                    not isinstance(rng, list)
                    or len(rng) != 2
                    or any(not isinstance(v, (int, float)) or isinstance(v, bool) for v in rng)
                ):
                    report.error(
                        f"{entry_path}.range", "value-shape-mismatch", "'range' must be [min, max]"
                    )

        duplicated = {key for key in declared if declared.count(key) > 1}
        for key in sorted(duplicated):
            report.error(
                f"{path}.editableEl",
                "duplicate-editable-key",
                f"key '{key}' is declared more than once",
            )

        if config is not None:
            declared_set = set(declared)
            config_set = set(config)
            for key in sorted(config_set - declared_set):
                report.error(
                    f"{path}.config.{key}",
                    "config-mismatch",
                    f"config key '{key}' has no editableEl entry",
                )
            for key in sorted(declared_set - config_set):
                report.error(
                    f"{path}.config.{key}",
                    "config-mismatch",
                    f"editableEl declares '{key}' but config has no value for it",
                )
            by_key = {
                entry["key"]: entry.get("type")
                for entry in editable
                if isinstance(entry, dict) and isinstance(entry.get("key"), str)
            }
            for key in sorted(declared_set & config_set):
                edit_type = by_key.get(key)
                if edit_type not in EDITABLE_TYPES:
                    continue
                if not value_matches(edit_type, config[key]):
                    report.error(
                        f"{path}.config.{key}",
                        "value-shape-mismatch",
                        f"value does not match control type '{edit_type}'",
                    )


# --- component validation ---------------------------------------------------

PARENT_TEMPLATE_CACHE: dict[Path, str] = {}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def extract_block(source: str, marker: str, open_char: str, close_char: str) -> str | None:
    """Return the text inside the first ``marker`` + ``open_char`` block."""
    match = re.search(re.escape(marker) + r"\s*:?\s*" + re.escape(open_char), source)
    if not match:
        return None
    depth = 0
    start = match.end() - 1
    for index in range(start, len(source)):
        char = source[index]
        if char == open_char:
            depth += 1
        elif char == close_char:
            depth -= 1
            if depth == 0:
                return source[start + 1 : index]
    return None


def top_level_keys(object_source: str) -> list[str]:
    """Keys at brace depth 0 of a JS object literal body (no braces included)."""
    keys: list[str] = []
    depth = 0
    quote: str | None = None
    index = 0
    length = len(object_source)
    while index < length:
        char = object_source[index]
        if quote:
            if char == "\\":
                index += 2
                continue
            if char == quote:
                quote = None
            index += 1
            continue
        if char in "\"'`":
            quote = char
            index += 1
            continue
        if char in "{[(":
            depth += 1
        elif char in "}])":
            depth -= 1
        elif depth == 0:
            match = re.match(r"\s*([A-Za-z_$][\w$]*)\s*:", object_source[index:])
            if match:
                keys.append(match.group(1))
                index += match.end()
                continue
        index += 1
    return keys


def array_item_objects(array_body: str) -> list[str]:
    """Split the body of a JS array literal into its top-level object literals."""
    items: list[str] = []
    depth = 0
    start = -1
    quote: str | None = None
    index = 0
    while index < len(array_body):
        char = array_body[index]
        if quote:
            if char == "\\":
                index += 2
                continue
            if char == quote:
                quote = None
            index += 1
            continue
        if char in "\"'`":
            quote = char
        elif char == "{":
            if depth == 0:
                start = index
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0 and start >= 0:
                items.append(array_body[start : index + 1])
                start = -1
        index += 1
    return items


def object_field(object_source: str, field: str) -> str | None:
    """First string value of ``field: "..."`` at any nesting inside an object."""
    match = re.search(re.escape(field) + r"\s*:\s*[\"']([^\"']*)[\"']", object_source)
    return match.group(1) if match else None


def schema_keys(schema_source: str) -> tuple[list[str], list[str], bool]:
    """Return ``(editData keys, config keys, has_base_spread)`` from a ``schema.ts``.

    The upstream ``editData`` is an ARRAY of control descriptors; ``range`` entries
    inside Select/Radio also carry a ``key`` field, so only the top-level ``key`` of
    each array item counts. ``...baseConfig`` pulls shared base* controls in from
    ``src/materials/common.ts``, which has no local default map.
    """
    edit_block = extract_block(schema_source, "editData", "[", "]") or ""
    config_block = extract_block(schema_source, "config", "{", "}") or ""
    edit_keys = [
        key
        for key in (object_field(item, "key") for item in array_item_objects(edit_block))
        if key
    ]
    has_spread = "..." in edit_block
    config_keys = top_level_keys(config_block)
    return edit_keys, config_keys, has_spread


def editdata_types(schema_source: str) -> list[str]:
    edit_block = extract_block(schema_source, "editData", "[", "]") or ""
    return [
        value
        for value in (object_field(item, "type") for item in array_item_objects(edit_block))
        if value
    ]


def validate_component(directory: Path, report: Report, allow_upstream: bool = False) -> None:
    if not directory.is_dir():
        report.error("$", "missing-file", f"'{directory}' is not a directory")
        return

    name = directory.name
    index_tsx = directory / "index.tsx"
    schema_ts = directory / "schema.ts"

    for required in (index_tsx, schema_ts):
        if not required.is_file():
            report.error(f"$.{required.name}", "missing-file", f"missing required file '{required.name}'")
        elif required.stat().st_size == 0:
            report.error(f"$.{required.name}", "empty-file", f"'{required.name}' is empty")

    if name in UPSTREAM_TYPES and not allow_upstream:
        report.error(
            "$.name",
            "type-collision",
            f"'{name}' already exists upstream (25 known types); pick a new name",
        )

    category = directory.parent.name
    if category not in CATEGORIES:
        report.error(
            f"$.category",
            "invalid-category",
            f"parent directory '{category}' must be one of base|media|visual|shop",
        )

    if schema_ts.is_file():
        source = read_text(schema_ts)
        edit_keys, config_keys, has_spread = schema_keys(source)
        if not edit_keys:
            report.error("$.schema.editData", "editdata-empty", "could not find any editData key")
        if not config_keys:
            report.error("$.schema.config", "config-empty", "could not find any config key")

        missing_default = set(edit_keys) - set(config_keys)
        if has_spread:
            # `...baseConfig` pulls the shared base* controls from common.ts.
            missing_default = {key for key in missing_default if not key.startswith("base")}

        for key in sorted(set(config_keys) - set(edit_keys)):
            if allow_upstream:
                # Upstream keeps internal-only keys in config (e.g. Carousel.tplImg).
                report.warning(
                    f"$.schema.config.{key}",
                    "editdata-config-mismatch",
                    f"config key '{key}' has no editData entry (internal-only upstream key)",
                )
            else:
                report.error(
                    f"$.schema.config.{key}",
                    "editdata-config-mismatch",
                    f"config key '{key}' has no editData entry",
                )
        for key in sorted(missing_default):
            report.error(
                f"$.schema.editData.{key}",
                "editdata-config-mismatch",
                f"editData declares '{key}' but config has no default",
            )

        for edit_type in editdata_types(source):
            if edit_type not in EDITABLE_TYPES:
                report.error(
                    "$.schema.editData[].type",
                    "unknown-editable-type",
                    f"'{edit_type}' is not one of the 15 control types",
                )

        edit_body = extract_block(source, "editData", "[", "]") or ""
        for chunk in array_item_objects(edit_body):
            entry_type = object_field(chunk, "type")
            if entry_type not in ("Select", "Radio"):
                continue
            choice_body = extract_block(chunk, "range", "[", "]")
            if not choice_body or not re.search(r"\bkey\s*:", choice_body) or not re.search(
                r"\btext\s*:", choice_body
            ):
                report.error(
                    "$.schema.editData[].range",
                    "value-shape-mismatch",
                    f"'{entry_type}' needs a range: [{{ key, text }}] choice list",
                )

    if index_tsx.is_file():
        source = read_text(index_tsx)
        if "isTpl" not in source:
            report.warning(
                "$.index.tsx",
                "missing-istpl",
                "handle `isTpl` so the canvas can render a lightweight placeholder",
            )
        if re.search(r"\bTODO\b", source):
            report.warning("$.index.tsx", "placeholder-pending", "the scaffold TODO marker is still present")

    # Registration lives in the component's own template.ts upstream (the category
    # template.ts only aggregates imports). Accept the category file as a fallback
    # for projects that keep a single flat registry.
    template_ts = directory / "template.ts"
    if not template_ts.is_file():
        template_ts = directory.parent / "template.ts"
    if not template_ts.is_file():
        report.error(
            "$.template.ts",
            "missing-file",
            "no template.ts found in the component directory or its category directory",
        )
    else:
        template_source = PARENT_TEMPLATE_CACHE.setdefault(template_ts, read_text(template_ts))
        pattern = re.compile(r"type:\s*[\"']" + re.escape(name) + r"[\"']")
        if not pattern.search(template_source):
            report.error(
                "$.template.ts",
                "missing-registration",
                f"no `type: \"{name}\"` entry found in {template_ts.name}",
            )
        else:
            match = re.search(
                r"type:\s*[\"']" + re.escape(name) + r"[\"'][^}]*?h:\s*([0-9]+)", template_source
            )
            if match and int(match.group(1)) <= 0:
                report.error("$.template.ts.h", "invalid-h", "registered h must be greater than zero")
            if not re.search(r"displayName\s*:", template_source):
                report.warning(
                    "$.template.ts",
                    "missing-display-name",
                    "template.ts should declare a displayName shown in the left panel",
                )


# --- schema mode ------------------------------------------------------------


def run_schema_check(document: Any, schema_path: Path, report: Report) -> int | None:
    try:
        import jsonschema  # noqa: PLC0415
    except ModuleNotFoundError:
        sys.stderr.write(
            "error: --schema needs the 'jsonschema' package (pip install jsonschema)\n"
        )
        return 2
    try:
        schema = json.loads(read_text(schema_path))
    except (OSError, json.JSONDecodeError) as exc:
        report.error("$schema", "invalid-json", f"cannot load schema: {exc}")
        return None
    validator = jsonschema.Draft202012Validator(schema)
    for error in sorted(validator.iter_errors(document), key=lambda err: list(err.path)):
        location = "$" + "".join(f".{part}" for part in error.path)
        report.error(location, "schema-violation", error.message)
    return None


# --- CLI --------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="validate_dsl.py",
        description="Validate a h5-Dooring page JSON document or component package.",
    )
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--input", type=Path, help="path to a page JSON file")
    target.add_argument("--component", type=Path, help="path to a component directory")
    parser.add_argument(
        "--upstream",
        action="store_true",
        help="validate an existing upstream component, so a known upstream name is not a collision",
    )
    parser.add_argument(
        "--schema",
        action="store_true",
        help="also validate the page against references/dooring-dsl.schema.json",
    )
    parser.add_argument(
        "--schema-file",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "references" / "dooring-dsl.schema.json",
        help="override the JSON Schema location",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    report = Report()

    if args.input is not None:
        try:
            document = json.loads(read_text(args.input))
        except OSError as exc:
            sys.stderr.write(f"error: cannot read {args.input}: {exc}\n")
            return 2
        except json.JSONDecodeError as exc:
            report.error("$", "invalid-json", f"{exc.msg} at line {exc.lineno} column {exc.colno}")
            return emit(report)
        validate_page(document, report)
        if args.schema:
            code = run_schema_check(document, args.schema_file, report)
            if code is not None:
                return code
    else:
        validate_component(args.component, report, allow_upstream=args.upstream)

    return emit(report)


if __name__ == "__main__":
    sys.exit(main())