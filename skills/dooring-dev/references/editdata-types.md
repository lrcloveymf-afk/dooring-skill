# `editData` / `editableEl` types

These are the control types the property panel can render. The enum has **15 values** in
the OSS code (`src/components/FormComponents/types.ts`, dispatched in
`src/core/renderer/FormRender.tsx`).

`editableEl` is the serialised page-JSON name; `editData` is the source `schema.ts` name.
They carry the same objects — the editor renames the field when it flattens `schema` into a
node.

| # | `type` | Value shape | Panel control |
| --- | --- | --- | --- |
| 1 | `Text` | `string` | single-line input |
| 2 | `TextArea` | `string` | multiline textarea |
| 3 | `RichText` | `string` | rich-text editor, HTML payload |
| 4 | `Number` | `number` | numeric input, honours `range` / `step` |
| 5 | `Color` | `string` | color picker; `rgba(r,g,b,a)` or `#hex` |
| 6 | `Select` | `string \| number` | dropdown; the entry must carry `range: { key, text }[]` |
| 7 | `Radio` | `string \| number` | radio group; the entry must carry `range: { key, text }[]` |
| 8 | `Switch` | `boolean` | toggle |
| 9 | `MutiText` | `string[]` | repeated text rows |
| 10 | `Upload` | `Upload[]` | image upload, list of items |
| 11 | `DataList` | `DataItem[]` | list editor (cards, carousel entries); optional `cropRate` |
| 12 | `CardPicker` | `string \| number` | card-style choice; optional `icons` list |
| 13 | `Table` | `TableRow[]` | two-column key/value rows |
| 14 | `Pos` | `[number \| null, number \| null]` | x/y pair; optional `placeObj: { text, link }` |
| 15 | `FormItems` | `FormItem[]` | nested form control list |

## Composite value shapes

### `Upload[]`

```json
[{ "uid": "up-1", "name": "cover.png", "status": "done", "url": "https://example.com/a.png" }]
```

`status` follows antd `UploadFile`: `"uploading" | "done" | "error" | "removed"`. Persist
only settled entries (`"done"` in practice); transient states must not be saved. `uid` is
unique per item.

### `DataList` item

```json
{ "id": "1", "title": "第一张", "desc": "说明", "link": "https://example.com", "type": "link", "imgUrl": [{ "uid": "u1", "name": "a.png", "status": "done", "url": "https://example.com/a.png" }] }
```

`title` is required; `desc`, `link`, `type`, `imgUrl` are optional. `id` is unique per list.

### `Table` row

```json
[ { "name": "周一", "value": 120 }, { "name": "周二", "value": 188 } ]
```

`value` must be numeric — the chart renderer plots it.

### `Pos`

```json
[0, 0]
```

Upstream declares `(number | undefined)[]`; this package stores `null` for an unset half so
the page stays valid JSON. Used by upload/floating widgets, not by `point`.

### `FormItems` nested item

```json
{ "id": "1", "type": "MySelect", "label": "城市", "placeholder": "请选择", "options": [{ "label": "北京", "value": "beijing" }] }
```

Nested `type` is a **form-control** enum, not the 15 above:
`MyTextTip | TextArea | Text | Number | MyRadio | MySelect | MyCheckbox | Date`.
`options` is required for `MyRadio`, `MySelect`, `MyCheckbox`; the upstream type declares
no `required` flag on form controls.

## Deliberately absent

Two names appear in upstream documentation but have **no implementation in the OSS code**:

- `FileList`
- `InteractionData`

Do not emit them, do not accept them as valid. `validate_dsl.py` reports
`unknown-editable-type` and the message should mention they are enterprise-only names.

## Choosing a control

- free text → `Text`; paragraph → `TextArea`; formatted copy → `RichText`
- size, spacing, radius, opacity → `Number` with a `range`
- any color token → `Color`
- 2–5 choices as a dropdown → `Select`; as visible options → `Radio`; as cards → `CardPicker`
- on/off → `Switch`
- list of text lines → `MutiText`
- image (single or gallery) → `Upload`
- repeating rich entries (banner cards) → `DataList`
- numeric series for charts → `Table`
- nested survey fields → `FormItems`

## Panel-label conventions

`editableEl[].name` is Chinese. Reuse the upstream vocabulary where a concept already has
one: `文本内容`, `文本颜色`, `字号`, `对齐方式`, `圆角`, `旋转角度`, `缩放比例`, `上传图片`,
`背景颜色`, `按钮颜色`, `提交接口`. A new label should be 2–6 characters and a noun.