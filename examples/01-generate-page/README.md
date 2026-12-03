# Example 1 — Generate a page from a request

**Request (zh):** "生成一个活动报名页：顶部一张轮播图，下面一个报名表单。"

**Request (en):** "Build a signup page: a carousel on top, a registration form
under it."

## What the agent is expected to do

1. Pick `Carousel` and `Form` from `references/component-spec.md` instead of
   inventing components.
2. Read `references/dsl-structure.md` for the node shape and the 24-column
   grid rule.
3. Lay the carousel at `y = 0, h = 82` and the form at `y = 84, h = 172` so
   they do not overlap, and keep `point.i` unique.
4. Keep `config` and `editableEl` key-identical.
5. Validate before claiming success.

The output of that work is `page.json`, in this directory.

## Reproduce

```bash
python skills/dooring-dev/scripts/validate_dsl.py --input examples/01-generate-page/page.json
python skills/dooring-dev/scripts/validate_dsl.py --input examples/01-generate-page/page.json --schema
```

Expected stdout, both times:

```json
{"ok": true, "errors": [], "warnings": []}
```

Exit code `0`.

## What would have failed

- `point.h` different from `item.h` → `h-mismatch`
- a `config` key with no matching `editableEl[].key` → `config-mismatch`
- two nodes sharing `point.i` → `duplicate-point-i`
- `x + w > 24` → `column-overflow` (warning)