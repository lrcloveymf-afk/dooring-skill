# Recipes

Five worked paths. Each ends with a command whose exit code decides whether the work is done.

---

## Recipe 1 — Generate a page from a brief

Brief (Chinese): 生成一个活动落地页：顶部标题，中间一张横幅图，底部一个报名表单。

1. Node plan: 3 nodes, `base/Text`, `base/Image`, `base/Form`.
2. Heights: 20 (title, 40px), 80 (banner, 160px), 172 (form, 344px).
3. `y` accumulation: 0, 20, 100. All `x: 0`, `w: 24`.
4. Write `page.json`, then:

```bash
python scripts/validate_dsl.py --input page.json
```

Expected:

```json
{ "ok": true, "errors": [], "warnings": [] }
```

If the form's `formControls` is empty, the run still passes structurally, but add at least
one control — an empty form renders as a bare button.

---

## Recipe 2 — Add a node to an existing page

1. Open the page, list nodes as `id / type / y / h`. Compute the new `y` as
   `max(y + h)` over nodes in the bottom-most row.
2. Append the node with a fresh `id` and a fresh `point.i`.
3. Re-validate; node count must rise by exactly one and ids must stay unique.

```bash
python scripts/validate_dsl.py --input page.json
```

Report the new node's `type`, its `y`, and the new total height in px (`y + h` rows × 2).

---

## Recipe 3 — Add a custom component

Request: 新增一个优惠券卡片组件，可配置标题、圆角、背景色。

```bash
python scripts/scaffold_component.py --name CouponCard --category base \
  --props "title:text,radius:number,bgColor:color" --out ./src/materials
```

`--out ./src/materials` writes `base/CouponCard/{index.tsx,index.less,schema.ts,template.ts}`.

Then, in the target project:

1. `schema.ts` — confirm `editData` keys are `title`, `radius`, `bgColor` and that `config`
   holds defaults for all three.
2. `index.tsx` — handle `isTpl` with a one-line placeholder.
3. `base/CouponCard/template.ts` — set the real Chinese `displayName` (2–6 characters).
   The registration object itself is already in the file the scaffold wrote:
4. `base/template.ts` — import the component module and add it to the array the
   category exports:

```ts
import CouponCard from "./CouponCard/template";
// ...inside the array:
CouponCard,
```

5. Validate:

```bash
python scripts/validate_dsl.py --component ./src/materials/base/CouponCard/
```

The script checks the four files, the key parity, the control types, the `h` value, and
whether the `template.ts` registration object is present. A missing registration is an
error: the component compiles but never shows up in the panel.

---

## Recipe 4 — Repair a rejected page

Validator output:

```json
{ "ok": false, "errors": [
  { "path": "tpl[1].item.category", "code": "invalid-category", "message": "category must be one of base|media|visual|shop" },
  { "path": "tpl[2].item.config.extra", "code": "config-mismatch", "message": "config key 'extra' has no editableEl entry" }
] }
```

Fix both, then re-run. Rules of thumb:

- `category: "visible"` → `"visual"`.
- a `config` key with no panel entry → either delete it from `config` or add an
  `editableEl` entry; pick whichever matches the user's intent, and say which you chose.
- `duplicate-id` → renumber with the upstream style `"n-1"`, `"n-2"`, … but keep any
  external references consistent.

Never suppress an error by loosening the file shape. The validator encodes the editor's
own contract.

---

## Recipe 5 — Turn a vague brief into a node plan

Brief: 做一个抽奖页面。

Do not guess. Ask up to three questions:

1. 抽奖形式是转盘、九宫格，还是列表抽卡？
2. 结果从哪里来——固定奖品文案，还是接口返回？
3. 需要用户信息表单吗？

Then map the answers onto the 25 existing types. A wheel or nine-grid has no existing type,
so the honest answer is: an image plus a `Button`-less `Notice`, or a new custom component —
and either path needs a decision from the user. Record the decision with
`x-confidence: low` if it is speculative.

---

## Verification summary

| Recipe | Command | Pass condition |
| --- | --- | --- |
| 1 | `validate_dsl.py --input page.json` | exit 0 |
| 2 | `validate_dsl.py --input page.json` | exit 0, ids unique |
| 3 | `validate_dsl.py --component <dir>` | exit 0, registration found |
| 4 | `validate_dsl.py --input page.json` | exit 0, previous codes gone |
| 5 | — | plan agreed before any file is written |