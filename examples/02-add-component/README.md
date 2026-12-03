# Example 2 — Add a component

**Request (zh):** "新增一个优惠券卡片组件 CouponCard，三个属性：标题、面额、券码。"

**Request (en):** "Add a CouponCard component with three props: title, amount,
and code."

## What the agent is expected to do

1. Check `references/component-spec.md` for the four-file convention and the
   `isTpl` placeholder rule.
2. Scaffold instead of hand-writing the skeleton:

   ```bash
   python skills/dooring-dev/scripts/scaffold_component.py \
     --name CouponCard --category base \
     --props "title:text,amount:number@0-999,code:text" \
     --out src/materials
   ```

   `--out` is the **materials root**; files land in
   `<out>/<category>/<Name>/`.
3. Keep `editData` and `config` key-identical in `schema.ts` (the scaffold
   already does; hand edits break it).
4. Set the real Chinese `displayName` in `CouponCard/template.ts`, then add the
   component to `src/materials/base/template.ts` — the category file only
   imports the component's template and tags the category:

   ```ts
   import CouponCard from "./CouponCard/template";

   const baseTemplate = [CouponCard];
   ```

5. Validate the directory:

   ```bash
   python skills/dooring-dev/scripts/validate_dsl.py \
     --component examples/02-add-component/src/materials/base/CouponCard
   ```

This directory contains the exact result of those commands:

```
src/materials/
  base/
    template.ts              # imports CouponCard/template, tags category: "base"
    CouponCard/
      index.tsx              # component with isTpl branch + TODO placeholder
      index.less
      schema.ts              # editData and config, same keys, same order
      template.ts            # registration: { type, h, displayName }
```

## Reproduce

```bash
cd examples/02-add-component
rm -rf src
python ../../skills/dooring-dev/scripts/scaffold_component.py \
  --name CouponCard --category base \
  --props "title:text,amount:number@0-999,code:text" --out src/materials
python ../../skills/dooring-dev/scripts/validate_dsl.py --component src/materials/base/CouponCard
```

Expected: the scaffold prints `"ok": true` plus the TODO list; the validator
prints `{"ok": true, "errors": [], "warnings": []}` and exits `0`.

Only `base/template.ts` (the category import) is hand-written; the scaffold
writes the per-component `template.ts` for you.

## Deliberate refusals

The scaffold stops, with exit code `1`, on:

- a name that is not PascalCase ASCII → `bad-name`
- a name that shadows one of the 25 upstream types → `name-collision`
- a directory that already exists → `exists` (override with `--force`)
- an unknown control in `--props` → `bad-props`