# Component spec

A component is a directory under `src/materials/<category>/<Type>/` plus one registration
line in the category's `template.ts`. There is no registry file to edit and no build step
unique to components.

## Files

| File | Required | Role |
| --- | --- | --- |
| `index.tsx` | yes | React component. Receives the flattened `config` fields as props plus `isTpl`. |
| `schema.ts` | yes | `export const schema = { editData, config }`. `editData` drives the property panel, `config` holds defaults. |
| `index.less` | no | private styles; class names must not be global |
| `template.ts` (parent) | yes | the category's panel entry list — append one descriptor per component |

### `schema.ts`

```ts
export const schema = {
  editData: [
    { key: "title", name: "标题", type: "Text" },
    { key: "radius", name: "圆角", type: "Number", range: [0, 40] },
  ],
  config: {
    title: "优惠券",
    radius: 8,
  },
};
```

- Every `editData` entry needs `key` and `name`; `type` selects the control and must come
  from the 15-value enum.
- `key` must exist in `config`, and every `config` key must have an `editData` entry.
  The property panel and the persisted data are the same key set by definition.
- `range` applies to `Number` only; it is a UI hint, the validator still accepts values
  outside it but reports a warning.

### `template.ts` entry

```ts
{ type: "CouponCard", h: 60, displayName: "优惠券卡片" }
```

- `type` — PascalCase, unique across all four categories.
- `h` — grid rows (one row is 2px), so `60` renders about 120px tall.
- `displayName` — Chinese label in the left panel.

## `index.tsx` contract

The component receives `config` keys as top-level props and `isTpl` as a flag:

```tsx
const CouponCard = (props: any) => {
  const { title, radius, isTpl } = props;
  if (isTpl) return <div className={styles.tpl}>优惠券</div>; // editor placeholder
  return <div className={styles.card}>{title}</div>;
};
export default CouponCard;
```

- `isTpl === true` is the thumbnail/ghost state inside the canvas while being dragged or in
  the component panel. It must be cheap to render and must not fetch data.
- Do not read from global state, route params, or `window` in the component body; the
  renderer mounts components outside the editor's provider tree.

## Category inventory (upstream, read-only reference)

| Category | Count | Types |
| --- | --- | --- |
| `base` | 13 | Carousel, Form, Header, Icon, Image, List, LongText, Notice, Qrcode, RichText, Tab, Text, WhiteTpl |
| `media` | 4 | Video, Audio, Map, Calendar |
| `visual` | 5 | Chart, Line, Pie, Area, XProgress |
| `shop` | 5 | ZhuanLan, List, Tab, Coupons, CardLabel |

27 directories, **25 unique `type` names**, because `List` and `Tab` exist twice.

## Known collisions and traps

1. **`List` and `Tab` are defined in both `base` and `shop`.** The materials schema merges
   categories in `base → media → visual → shop` order, so the `shop` copy wins at runtime.
   A new component must not reuse either name, and a request for "List" or "Tab" must
   specify which implementation is meant.
2. **`category` strings in `template.ts` are `base | media | visual | shop`.** The editor's
   `ComponentsType` union contains `"visible"`, which does not exist on disk; the preview
   path falls back to `Text`. Write `visual` in data.
3. **`...baseConfig` is not universal.** Only `Header`, `Image` and `List` spread the seven
   common style keys (`baseTop`, `baseLeft`, `baseRadius`, `baseRotate`, `baseScale`,
   `baseHeight`, `baseWidth`) into their `editData`/`config`. A new component that wants
   these must declare them explicitly; never assume they arrive for free.
4. **Do not shadow an existing global class.** `index.less` must be scoped (CSS modules or
   a unique prefix); the app ships a global stylesheet.

## Naming rules for new components

- `type`: PascalCase ASCII, 3–20 chars, no digits-only, no existing name (see inventory).
- Directory name equals `type`.
- `displayName`: 2–6 Chinese characters, noun phrase.
- `config` keys: lowerCamelCase ASCII; `editableEl[].name` is the Chinese label.

## Verification

```bash
python scripts/validate_dsl.py --component src/materials/base/CouponCard/
tsc --noEmit   # only if the target project type-checks materials
```

The component check verifies: three files present, `template.ts` registration present,
`editData` keys equal `config` keys, every `editData[].type` known, `type` not colliding
with the 25 upstream names, and `h` numeric.