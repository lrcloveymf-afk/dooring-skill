#!/usr/bin/env python3
"""Scaffold a custom h5-Dooring component package.

Writes ``index.tsx``, ``index.less`` and ``schema.ts`` for one component under
``<out>/<category>/<Name>/`` and prints the remaining manual steps.

Usage::

    python scaffold_component.py --name CouponCard --category base \
        --props "title:text,radius:number@0-40,bgColor:color" --out ./src/materials

``--props`` is a comma-separated list of ``key:control`` entries. A control may carry a
numeric range as ``number@0-40``. Accepted controls are the 15 editor types in lower
case (``text``, ``textarea``, ``richtext``, ``number``, ``color``, ``select``, ``radio``,
``switch``, ``mutitext``, ``upload``, ``datalist``, ``cardpicker``, ``table``, ``pos``,
``formitems``).

Output is a single JSON object on stdout: ``{ok, files, todos, next_step}``.
Exit codes: 0 created, 1 refused (bad or colliding name, existing directory), 2 bad usage.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

CATEGORIES = ("base", "media", "visual", "shop")

CONTROL_TYPES = {
    "text": "Text",
    "textarea": "TextArea",
    "richtext": "RichText",
    "number": "Number",
    "color": "Color",
    "select": "Select",
    "radio": "Radio",
    "switch": "Switch",
    "mutitext": "MutiText",
    "upload": "Upload",
    "datalist": "DataList",
    "cardpicker": "CardPicker",
    "table": "Table",
    "pos": "Pos",
    "formitems": "FormItems",
}

GENERIC_NAMES = ("helper", "utils", "tools", "stuff", "thing", "misc", "general")

UPSTREAM_TYPES = (
    "Area", "Audio", "Calendar", "CardLabel", "Carousel", "Chart", "Coupons", "Form",
    "Header", "Icon", "Image", "Line", "List", "LongText", "Map", "Notice", "Pie",
    "Qrcode", "RichText", "Tab", "Text", "Video", "WhiteTpl", "XProgress", "ZhuanLan",
)

DEFAULT_LABELS = {
    "title": "标题",
    "text": "文本内容",
    "desc": "描述",
    "color": "颜色",
    "bgColor": "背景颜色",
    "radius": "圆角",
    "size": "字号",
    "fontSize": "字号",
    "align": "对齐方式",
    "url": "链接地址",
    "imgUrl": "上传图片",
    "items": "列表数据",
    "data": "数据",
}

PASCAL_RE = re.compile(r"^[A-Z][A-Za-z0-9]{2,24}$")


class Refusal(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


# --- prop parsing -----------------------------------------------------------


def parse_props(raw: str) -> list[dict[str, Any]]:
    """Turn ``"title:text,radius:number@0-40"`` into wire specs."""
    specs: list[dict[str, Any]] = []
    for chunk in [part.strip() for part in raw.split(",") if part.strip()]:
        control_part, _, range_part = chunk.partition("@")
        key, _, control = control_part.partition(":")
        key = key.strip()
        control = control.strip().lower()
        if not key or not control:
            raise Refusal("bad-props", f"cannot parse prop '{chunk}', expected key:control")
        if not re.match(r"^[a-z][A-Za-z0-9]{0,40}$", key):
            raise Refusal("bad-props", f"prop key '{key}' is not lowerCamelCase")
        if control not in CONTROL_TYPES:
            raise Refusal(
                "bad-props",
                f"control '{control}' is unknown; use one of {', '.join(sorted(CONTROL_TYPES))}",
            )
        spec: dict[str, Any] = {"key": key, "control": control, "type": CONTROL_TYPES[control]}
        if range_part:
            try:
                low, high = (int(part) for part in range_part.split("-", 1))
            except ValueError as exc:
                raise Refusal("bad-props", f"range '{range_part}' must look like 0-40") from exc
            if low >= high:
                raise Refusal("bad-props", f"range '{range_part}' must have min < max")
            spec["range"] = [low, high]
        specs.append(spec)
    if not specs:
        raise Refusal("bad-props", "at least one --props entry is required")
    return specs


def label_for(key: str, control: str) -> str:
    if key in DEFAULT_LABELS:
        return DEFAULT_LABELS[key]
    if control == "color":
        return "颜色"
    if control == "upload":
        return "上传图片"
    if control in ("datalist", "table", "formitems", "mutitext"):
        return "列表数据"
    if control == "number":
        return "数值"
    return key


def default_value(spec: dict[str, Any]) -> Any:
    control = spec["control"]
    low = spec.get("range", [0, 100])[0]
    if control in ("text", "textarea", "richtext"):
        return "示例文本"
    if control == "number":
        return low
    if control == "color":
        return "rgba(31,35,41,1)"
    if control in ("select", "radio", "cardpicker"):
        return ""
    if control == "switch":
        return False
    if control == "mutitext":
        return ["示例文本"]
    if control == "upload":
        return [{"uid": "up-1", "name": "sample.png", "status": "done", "url": "https://example.com/sample.png"}]
    if control == "pos":
        return [0, 0]
    if control == "table":
        return [{"name": "示例", "value": 1}]
    if control == "datalist":
        return [{"id": "1", "title": "示例条目"}]
    if control == "formitems":
        return [{"id": "1", "type": "Text", "label": "字段", "placeholder": "请输入"}]
    return ""


# --- templates --------------------------------------------------------------


def ts_string(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render_schema(name: str, specs: list[dict[str, Any]]) -> str:
    edit_rows: list[str] = []
    config_rows: list[str] = []
    for spec in specs:
        entry = f'    {{ key: {ts_string(spec["key"])}, name: {ts_string(label_for(spec["key"], spec["control"]))}, type: {ts_string(spec["type"])}'
        if "range" in spec:
            entry += f', range: {json.dumps(spec["range"]).replace(" ", "")}'
        entry += " },"
        edit_rows.append(entry)
        value = json.dumps(default_value(spec), ensure_ascii=False)
        config_rows.append(f"    {spec['key']}: {value},")
    lines = [
        f"// schema for {name}; keep editData keys and config keys identical.",
        "export const schema = {",
        "  editData: [",
        *edit_rows,
        "  ],",
        "  config: {",
        *config_rows,
        "  },",
        "};",
    ]
    return "\n".join(lines) + "\n"


def render_component(name: str, specs: list[dict[str, Any]]) -> str:
    destructured = ", ".join(spec["key"] for spec in specs)
    prop_lines = "\n".join(f"  {spec['key']}: any;" for spec in specs)
    preview = specs[0]["key"] if specs else "title"
    return (
        f"import React from 'react';\n"
        f"import styles from './index.less';\n\n"
        f"interface {name}Props {{\n"
        f"{prop_lines}\n"
        f"  isTpl?: boolean;\n"
        f"}}\n\n"
        f"const {name} = (props: {name}Props) => {{\n"
        f"  const {{ {destructured}, isTpl }} = props;\n\n"
        f"  if (isTpl) {{\n"
        f"    return <div className={{styles.tpl}}>TODO_PLACEHOLDER</div>;\n"
        f"  }}\n\n"
        f"  return (\n"
        f"    <div className={{styles.wrap}}>\n"
        f"      <div className={{styles.main}}>{{{preview}}}</div>\n"
        f"    </div>\n"
        f"  );\n"
        f"}};\n\n"
        f"export default {name};\n"
    ).replace("TODO_PLACEHOLDER", label_for(specs[0]["key"], specs[0]["control"]) if specs else name)


def render_styles(name: str, specs: list[dict[str, Any]]) -> str:
    return (
        f"/* TODO: scope every selector under .{name.lower()}-* to avoid global leakage. */\n"
        f".wrap {{\n  width: 100%;\n  box-sizing: border-box;\n}}\n\n"
        f".main {{\n  padding: 8px;\n}}\n\n"
        f".tpl {{\n  padding: 12px;\n  text-align: center;\n  color: #999;\n  background: #f5f5f5;\n  border: 1px dashed #d9d9d9;\n  border-radius: 4px;\n}}\n"
    )


def render_template(name: str, h: int, display_name: str) -> str:
    """Per-component registration object, mirroring <Name>/template.ts upstream."""
    return (
        "const template = {\n"
        f'  type: "{name}",\n'
        f"  h: {h},\n"
        f'  displayName: "{display_name}"\n'
        "};\n"
        "export default template;\n"
    )


# --- main -------------------------------------------------------------------


def preflight(name: str, category: str, target: Path, force: bool) -> None:
    if not PASCAL_RE.match(name):
        raise Refusal("bad-name", f"'{name}' must be PascalCase ASCII, 3-25 chars (e.g. CouponCard)")
    if name in GENERIC_NAMES:
        raise Refusal("bad-name", f"'{name}' is too generic to be a component name")
    if name in UPSTREAM_TYPES:
        raise Refusal(
            "name-collision",
            f"'{name}' already exists upstream (25 known types); pick another name "
            "(List and Tab are already duplicated between base and shop)",
        )
    if category not in CATEGORIES:
        raise Refusal("bad-category", f"category must be one of {'|'.join(CATEGORIES)}")
    if target.exists() and not force:
        raise Refusal("exists", f"'{target}' already exists; pass --force to overwrite")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="scaffold_component.py", description="Create a h5-Dooring component package skeleton."
    )
    parser.add_argument("--name", required=True, help="PascalCase component type, e.g. CouponCard")
    parser.add_argument("--category", required=True, choices=CATEGORIES, help="materials category")
    parser.add_argument(
        "--props",
        required=True,
        help='comma list, e.g. "title:text,radius:number@0-40,bgColor:color"',
    )
    parser.add_argument(
        "--out",
        required=True,
        type=Path,
        help="materials root; files land in <out>/<category>/<Name>/",
    )
    parser.add_argument("--h", type=int, default=40, help="grid rows for the template.ts entry (default 40)")
    parser.add_argument("--force", action="store_true", help="overwrite an existing directory")
    args = parser.parse_args(argv)

    try:
        specs = parse_props(args.props)
        if args.h <= 0:
            raise Refusal("bad-h", "--h must be greater than zero")
        target = args.out / args.category / args.name
        preflight(args.name, args.category, target, args.force)
    except Refusal as refusal:
        sys.stdout.write(
            json.dumps({"ok": False, "error": refusal.code, "message": refusal.message}, ensure_ascii=False, indent=2) + "\n"
        )
        return 1

    target.mkdir(parents=True, exist_ok=True)
    display_name = label_for(specs[0]["key"], specs[0]["control"]) if specs else args.name
    files = {
        "index.tsx": render_component(args.name, specs),
        "index.less": render_styles(args.name, specs),
        "schema.ts": render_schema(args.name, specs),
        "template.ts": render_template(args.name, args.h, display_name),
    }
    written: list[str] = []
    for filename, content in files.items():
        path = target / filename
        path.write_text(content, encoding="utf-8", newline="\n")
        written.append(str(path))

    todos = [
        f"Replace the TODO marker in {args.name}/index.tsx with the real placeholder markup",
        f"Give {args.name}/index.less scoped class names (CSS modules are fine)",
        "Fill in real option lists for any select/radio/cardpicker prop",
        f"Rename displayName in {args.name}/template.ts to a 2-6 character Chinese label",
        f"Add an import + entry for {args.name}/template.ts in src/materials/{args.category}/template.ts",
    ]
    registration = f'{{ type: "{args.name}", h: {args.h}, displayName: "{display_name}" }}'
    payload = {
        "ok": True,
        "name": args.name,
        "category": args.category,
        "files": written,
        "todos": todos,
        "registration": registration,
        "next_step": f"python scripts/validate_dsl.py --component {target}",
    }
    sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())