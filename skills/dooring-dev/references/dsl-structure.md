# DSL structure

The whole page document is:

```json
{ "pageConfig": { ... }, "tpl": [ <node>, <node>, ... ] }
```

`tpl` order is canvas paint order: later nodes sit on top. `pageConfig` is page-level.
Both keys are top-level and required when the file is meant for import.

## Node

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | string | yes | unique in the file; upstream uses `uuid(6,10)` → e.g. `"879742"`. Any unique string works. |
| `item` | object | yes | component instance payload, see below |
| `point` | object | yes | grid-layout rectangle |
| `status` | `"inToCanvas"` | yes | only value the source ever writes; other values are not handled |

### `item`

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `type` | string | yes | one of 15 editor types (`references/editdata-types.md`) |
| `config` | object | yes | flattened component props; keys mirror `editableEl` |
| `h` | number | yes | same value as `point.h` |
| `editableEl` | array | yes | property-panel descriptors |
| `category` | string | yes | `base \| media \| visual \| shop` |

`config` is not a free-form blob: each key must be a panel-editable field. Compute-only
props belong inside the component, not in `config`, because the panel would render a
control for them.

### `point`

| Field | Notes |
| --- | --- |
| `i` | grid item key, unique per node; upstream writes `"x-<n>"`, any unique string works |
| `x` | column offset, `0..23` (24-column grid) |
| `y` | row offset, in **grid rows** — one row is 2px |
| `w` | width in columns, `1..24` |
| `h` | height in grid rows — one row is 2px |
| `isBounded` | boolean; upstream writes `true` |

Stack nodes with `y_next = y_prev + h_prev`. Two nodes may share a row when `x_next =
x_prev + w_prev` and the widths fit in 24.

### `editableEl[]`

| Field | Required | Notes |
| --- | --- | --- |
| `key` | yes | must exist in `config`; the union of keys must equal `config`'s keys |
| `name` | yes | Chinese panel label, short and concrete |
| `type` | yes | one of the 15; drives which control renders |
| `range` | no | `[min, max]`, for `Number` |
| `step` | no | numeric step, for `Number` |

## `pageConfig`

| Field | Notes | Confidence |
| --- | --- | --- |
| `title` | page title used by export and share | high |
| `bgColor` | CSS color for the page background | high |
| `bgImage` | `Upload` array (one item) for a background image | low — renderer reads it, the save path never writes it |
| `status` | page publish state when read from an API | medium |

Any other key is unverified. If a task needs one, record it with `x-confidence: low`
rather than emitting a plausible-looking field.

## Confidence ratings

| Layer | Rating | Evidence |
| --- | --- | --- |
| `tpl` node shape | high | source models and official API doc agree |
| `pageConfig` envelope | medium | documented with full samples; the editor's own export writes only `tpl` |
| `pageConfig.bgImage` | low | read by the renderer, absent from the save path |

`references/dooring-dsl.schema.json` annotates this with `x-confidence` on each definition.

## Minimal valid page

```json
{
  "pageConfig": { "title": "Demo", "bgColor": "#ffffff" },
  "tpl": [
    {
      "id": "n-1",
      "item": {
        "type": "Text",
        "config": { "text": "Hello", "color": "rgba(31,35,41,1)", "fontSize": 18, "align": "center", "lineHeight": 1.6 },
        "h": 20,
        "editableEl": [
          { "key": "text", "name": "文本内容", "type": "Text" },
          { "key": "color", "name": "文本颜色", "type": "Color" },
          { "key": "fontSize", "name": "字号", "type": "Number", "range": [12, 40] },
          { "key": "align", "name": "对齐方式", "type": "Select" },
          { "key": "lineHeight", "name": "行高", "type": "Number", "range": [1, 3], "step": 0.1 }
        ],
        "category": "base"
      },
      "point": { "i": "x-0", "x": 0, "y": 0, "w": 24, "h": 20, "isBounded": true },
      "status": "inToCanvas"
    }
  ]
}
```

## Export envelope caveat

The editor's own JSON export (`downLoadJson`) serialises the node array only — it writes a
bare `tpl` array, not `{ pageConfig, tpl }`. The envelope exists in the API contract and in
the official doc samples. So a file produced here is import-compatible, but a file exported
from the editor needs the envelope added before it round-trips through this contract.

## Common structural errors

- `config` and `editableEl` key sets differ by one key — the panel silently drops the
  extra `config` entry, which then never round-trips.
- `item.h` and `point.h` disagree — the canvas uses `point.h`, the panel shows `item.h`.
- duplicate `id` — the second node overwrites the first in the editor's node map.
- `category: "visible"` — the editor's own typo; use `visual`.