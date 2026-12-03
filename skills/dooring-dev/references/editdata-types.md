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
| 6 | `Select` | `string` | dropdown, must match a declared option |
| 7 | `Radio` | `string` | radio group, must match a declared option |
| 8 | `Switch` | `boolean` | toggle |
| 9 | `MutiText` | `string[]` | repeated text rows |
| 10 | `Upload` | `Upload[]` | image upload, list of items |
| 11 | `DataList` | `DataItem[]` | list editor (cards, carousel entries) |
| 12 | `CardPicker` | `string` | card-style choice, must match a declared option |
| 13 | `Table` | `TableRow[]` | two-column key/value rows |
| 14 | `Pos` | `[number, number]` | x/y position pair |
| 15 | `FormItems` | `FormItem[]` | nested form control list |

## Composite value shapes

### `Upload[]`

```json
[{ "uid": "up-1", "name": "cover.png", "status": "done", "url": "https://example.com/a.png" }]
```

`status` is `"done"` for an uploaded asset; other statuses are transient UI states and must
not be persisted. `uid` is unique per item.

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

Two numbers; `null` is not accepted. Used by upload/floating widgets, not by `point`.

### `FormItems` nested item

```json
{ "id": "1", "type": "MySelect", "label": "城市", "placeholder": "请选择", "options": [{ "label": "北京", "value": "beijing" }], "required": true }
```

Nested `type` is a **form-control** enum, not the 15 above:
`MyTextTip | TextArea | Text | Number | MyRadio | MySelect | MyCheckbox | Date`.
`options` is required for `MyRadio`, `MySelect`, `MyCheckbox`; `required` is optional.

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