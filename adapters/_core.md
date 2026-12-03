<!-- Shared body for every agent adapter. Rendered by scripts/render_adapters.py; do not edit the generated copies. -->
# dooring-dev

h5-Dooring page DSL and custom-component work. Full instructions live in
`{{SKILL_DIR}}/SKILL.md`; this file is the entry point for agents that do not
read skill bundles directly.

## When this applies

- writing or repairing a page JSON file (`{ "pageConfig": ..., "tpl": [...] }`) that the
  h5-Dooring editor can import;
- adding a custom component under a target project's `src/materials/<category>/<Type>/`;
- picking an editor field type, or aligning a `config` object with its property panel;
- 生成或修改 h5-Dooring 页面 JSON、新增自定义组件、校验 editData 与属性面板一致性、
  排查轮播图与报名表单页面。

## Rules that are never optional

1. `type` is one of exactly 15 editor types. Never invent one. `FileList` and
   `InteractionData` appear in upstream docs but do not exist in the OSS code.
2. `category` is `base | media | visual | shop`. `visible` is an upstream typo in the
   editor; never write it into data.
3. In one node, the key set of `config` equals the key set of `editableEl`, same spelling.
4. `item.h` equals `point.h`; one grid row is 2px.
5. Never reuse an existing `type` — `List` and `Tab` already collide between categories.
6. Copy the protocol and field names only. Upstream is GPL-3.0; this package is MIT.

## Validate before delivering

```sh
python {{SKILL_DIR}}/scripts/validate_dsl.py --input page.json --schema
python {{SKILL_DIR}}/scripts/validate_dsl.py --component src/materials/base/MyCard --upstream
python {{SKILL_DIR}}/scripts/scaffold_component.py --name MyCard --category base \
  --props "heading:text,radius:number@0-40" --out src/materials
```

A page or component without a clean validator run is not delivered.

## Read next

- `{{SKILL_DIR}}/SKILL.md` — the two workflows, output format, edge cases
- `{{SKILL_DIR}}/references/dsl-structure.md` — page envelope, node shape, grid
- `{{SKILL_DIR}}/references/component-spec.md` — four-file package, registration
- `{{SKILL_DIR}}/references/editdata-types.md` — the 15 editor types and value shapes
- `{{SKILL_DIR}}/references/api-usage.md` — backend API used only by the editor
- `{{SKILL_DIR}}/references/recipes.md` — worked page and component recipes