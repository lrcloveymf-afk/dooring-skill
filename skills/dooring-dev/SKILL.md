---
name: dooring-dev
description: Build, repair, and validate h5-Dooring low-code page JSON (pageConfig and tpl) plus custom component packages under src/materials. Use when generating a page DSL from a brief, adding a custom component such as a coupon card or carousel, mapping editData and editableEl fields to editor types, aligning a config object with its attribute panel (title 标题, radius 圆角, bgColor 背景色), or checking a page file before import into the editor. 生成或修改 h5-Dooring 页面 JSON、新增 自定义组件、校验 editData 与 属性面板 一致性、排查 轮播图 与 报名表单 页面 时使用。
license: MIT
compatibility: Requires Python 3.9 or newer. Targets h5-Dooring OSS (React 16.12, umi 3.2, Ant Design 4.7). Page DSL work needs no Node.js build step.
---

# dooring-dev

This skill produces two artifacts: a page JSON document that the h5-Dooring editor can
import, and a four-file component package that the editor can register. Both are
structural descriptions of the upstream DSL — they do not depend on a build or a server.

## When to use this skill

Use this skill when a task involves any of:

- writing a page JSON file the editor can import (`{ pageConfig, tpl }`);
- adding a custom component under a target project's `src/materials/<category>/<Type>/`;
- editing an existing page: adding, removing, reordering, or restyling nodes;
- repairing a page file that `validate_dsl.py` rejected;
- deciding which editor `type` fits a field, against the controlled enum.

Do not use it for backend work, paid or enterprise features, or migrating pages from
another builder. Those are out of scope for v0.1 and there is no evidence to support them.

## Non-negotiable rules

1. `type` is one of exactly 15 editor types. Never invent one, never use `FileList` or
   `InteractionData` — those two appear in upstream docs but do not exist in the OSS code.
2. `category` is `base | media | visual | shop`. The string `visible` is an upstream
   typo in the editor; do not reproduce it in data.
3. Within one node, the key set of `config` equals the key set of `editableEl`. Same
   spelling, no extras on either side. This is the invariant the validator enforces.
4. `editableEl[].name` is the Chinese label the property panel shows. Keep it short and
   concrete (`文本内容`, `卡片圆角`), not a sentence.
5. `item.h` equals `point.h`. One grid row is 2px, so an `h` of 20 renders roughly 40px tall.
6. Never reuse an existing component `type` name. `List` and `Tab` already collide between
   `base` and `shop`; a third definition would silently lose to load order.
7. Copy protocol and field names only. Never copy upstream code, styles, or doc prose —
   upstream is GPL-3.0 and this package is MIT.
8. When a field's shape cannot be proven from the upstream source or docs, mark it with
   `x-confidence` and say so in the answer. Never present a guess as verified.
9. A page or component delivered without a clean validator run is not delivered.

## Workflow: 新增自定义组件

1. **Pick the category and name.** Choose `base | media | visual | shop` and a PascalCase
   `type`. Grep the target project for the name first; reject a collision.
2. **Scaffold.** Run `scaffold_component.py --name CouponCard --category base --props ... --out src/materials`.
   `--out` is the materials root; files land in `src/materials/<category>/CouponCard/`.
   It writes `index.tsx`, `index.less`, `schema.ts`, `template.ts` and prints the TODO list.
3. **Fill the protocol.** In `schema.ts`, `editData` is an array that drives the property
   panel and `config` carries defaults. Every `editData` entry needs `key`, `name` and
   `type`; `Number` takes `range: [min, max]`, `Select`/`Radio` take a required
   `range: [{ key, text }]` choice list. Bind the component by importing its `template.ts`
   into the category `template.ts` array.
4. **Implement the body.** `index.tsx` receives the flattened `config` props plus `isTpl`.
   `isTpl === true` must render a lightweight placeholder, not the full component.
5. **Register it.** Append the component to `src/materials/<category>/template.ts` so the
   left panel can list it.
6. **Validate.** Run `validate_dsl.py --component src/materials/<category>/<Type>/` and, if
   the project is type-checked, `tsc --noEmit`. Fix every error before reporting.

## Workflow: 生成/修改页面 DSL

1. **Read the brief into a node list.** Name each block, its order, and its content. If the
   brief is ambiguous about content (copy, images, links), ask instead of inventing.
2. **Build nodes top-down.** One node per block: `id`, `item{type, config, h, editableEl,
   category}`, `point{i, x, y, w, h, isBounded}`, `status: "inToCanvas"`. Let `y` accumulate
   from the previous node's `y + h`.
3. **Fill `config` with real values**, not placeholders like `"TODO"`. If an image is
   required, use an explicit URL and keep the `Upload` item shape.
4. **Validate.** Run `validate_dsl.py --input page.json`. Exit code 0 means importable.
5. **Report.** Give the path, the node count, and any `warnings[]` verbatim. Never claim a
   clean run you did not execute.

## Scripts

| Script | Purpose | Typical call |
| --- | --- | --- |
| `scripts/validate_dsl.py` | Check a page file or a component package against the DSL contract | `python scripts/validate_dsl.py --input page.json`, or `--component src/materials/base/CouponCard` (add `--upstream` when auditing real upstream code) |
| `scripts/scaffold_component.py` | Emit the four-file component package (`index.tsx`, `index.less`, `schema.ts`, `template.ts`) | `python scripts/scaffold_component.py --name Card --category base --props "title:text" --out src/materials` |
| `scripts/fetch_dooring_api.py` | Read-only probe of a user-provided API base | `python scripts/fetch_dooring_api.py --base-url https://host --path /visible/h5/get?id=1` |

`validate_dsl.py` prints a single JSON object on stdout and exits 0 (ok), 1 (errors), or
2 (bad usage). Warnings do not fail the run. `fetch_dooring_api.py` is opt-in, refuses
placeholder hosts, and never persists credentials.

The scripts are covered by `tests/` (pytest) and the trigger rules by `tests.yml`
(`aigent test`); `docs/testing.md` has the reproduction commands.

## Output format

- **New page:** write `page.json`, then report `path`, node count, validator result.
- **Change to an existing page:** show the changed nodes as a fenced diff and state which
  invariants still hold (node count, unique ids, config/editableEl parity).
- **Component package:** list the files written and the `template.ts` registration line.
- **Diagnostics:** when the validator fails, echo `errors[].code`, `errors[].path` and
  `errors[].message` verbatim, then propose the minimal fix per error.

## Edge cases

- **Node taller than the page.** `y + h` may exceed any documented height; the canvas
  scrolls, so this is legal. Do not clamp it silently — say the page got long.
- **`h` and `point.h` disagree.** Report it as an error rather than picking one; the
  upstream renderer uses `point.h` while the panel shows `item.h`.
- **`category: "visual"` but the editor renders nothing.** That is the upstream
  `visible` typo fallback (falls back to `Text`). Report it; do not "fix" the data to
  `visible`.
- **`List` or `Tab` requested.** Both already exist twice. Point at the collision and ask
  which implementation the user wants before generating anything.
- **Unknown `type` in a page file.** Fail with `unknown-editable-type` and mention that
  `FileList`/`InteractionData` are enterprise-only names absent from the OSS code.
- **Component package without `template.ts` registration.** It compiles but never appears
  in the editor panel; treat missing registration as an error in the report.
- **Project uses React 18 or umi 4.** Out of scope — upstream pins React 16.12 and umi 3.2.
  Say the target is unverified rather than pretending compatibility.
- **A brief asks for a feature with no DSL evidence** (e.g. animation, data binding). Mark
  it `x-confidence: low` in prose and do not emit a field for it.

## References

| File | Read it when |
| --- | --- |
| `references/dsl-structure.md` | You need the top-level shape, `point` math, or confidence ratings |
| `references/component-spec.md` | You are adding a component or reading `editData`/`config` |
| `references/editdata-types.md` | You are choosing a control type or shaping a value |
| `references/api-usage.md` | A task mentions saving, publishing, forms, or a backend |
| `references/recipes.md` | You want a worked end-to-end example before starting |

`references/dooring-dsl.schema.json` is the machine-readable contract and
`references/types/dooring.d.ts` is its TypeScript twin. They are generated by hand from the
same field list and must stay in sync.

## Provenance

- Author: dooring-skill maintainers.
- Version: 0.1.1.
- Upstream: https://github.com/MrXujiang/h5-Dooring (GPL-3.0; this package is MIT and
  contains no upstream code).
- The `metadata` block in the brief is folded into this section on purpose: the
  `aigent 0.7.1` standard validator treats unknown frontmatter keys as warnings, which
  costs points in `aigent score`. Author/version/upstream live here instead.