# Running against the real h5-Dooring repository

This package was written from a careful reading of the upstream sources. To check that the
contract matches reality, the validators were pointed at an actual checkout of
`MrXujiang/h5-Dooring` (master, GPL-3.0) kept **outside** this repository at
`D:/h5/real/h5-Dooring`. Nothing from that checkout is copied here; it is only read.

## How the upstream copy was obtained

`codeload.github.com` tarballs were throttled to a crawl on the test machine and
PowerShell's `Invoke-WebRequest` / `curl.exe` failed with
`schannel SEC_E_NO_CREDENTIALS (0x8009030e)`. The working path was:

1. `api.github.com/repos/MrXujiang/h5-Dooring/git/trees/master?recursive=1` — file list
   (385 blobs, ~13 s).
2. `raw.githubusercontent.com/.../master/<path>` — per-file download for `src/materials/**`
   (117 files) plus `src/components/FormComponents/**`, `src/pages/editor/**`,
   `src/core/**`, `src/utils/**` (42 files), 4 workers, retries on
   `UNEXPECTED_EOF_WHILE_READING`.

The repository ships **no page-JSON sample**, so page structure comes from the editor
sources only.

## What matches

- Component directory layout: `<category>/<Name>/{index.tsx, schema.ts, template.ts, index.less}`.
- `editableEl` uses `{ key, name, type, range?, ... }`; no `value` field.
- Placement: `point: { i: "x-<index>", x, y, w, h, isBounded }`, `status: "inToCanvas"`,
  `item.h === point.h`, grid rows of 2px, 24 columns, `"x-<index>"` keys.
- The 15 editable types and the 8 nested form-control types, the 4 categories and the
  `List`/`Tab` duplicates, `...baseConfig` being used only by `Header`, `Image` and `List`.

## What was wrong and is now fixed

1. **`editData` is an array, and the descriptor lives next to the component.** The category
   `template.ts` only aggregates per-component `template.ts` files. The first draft treated
   the registration as a line in the category file. The validator now looks in the component
   directory first and falls back to the category file.
2. **`range` has two shapes.** `Number` takes `[min, max]`; `Select` / `Radio` take a
   `{ key, text }[]` choice list and the real editor requires it. The first draft validated
   every `range` as `[min, max]`, and modelled `Select` options as `{ label, value }`
   (`baseFormOptionsType`, which is actually the *form-control* option type).
3. **`range` options contain `key:` keys, which broke naive key extraction.** The component
   reader used `re.findall(r"key:\s*[..]")` over the whole `editData` block, so every
   `{ key: "300" }` inside a `Select` range was reported as a missing `config` key. It now
   walks each array entry and only reads its top-level keys (and understands `...baseConfig`
   spreads).
4. **`placeObj` / `cropRate` / `icons` are optional in practice.** The `types.ts` interfaces
   declare them, but most components omit them (`Image.translate` has no `placeObj`,
   `Carousel.imgList` has no `cropRate`). Requiring them rejected 7 of 27 valid components.
   They stay in the schema as optional, shape-checked properties.
5. **`UploadItem.status` is the antd `UploadFile` union** — `uploading | done | error |
   removed` — not a `"done"` constant.
6. **`Pos` is `(number | undefined)[]` upstream**, so the package stores `null` for an
   unset half and documents that translation.
7. **`FormItem` has no `required` flag** in `types.ts`; it was removed from the contract.

## Verification run

```bash
# every real component package
python D:/h5/tools/check_real_components.py          # 27 components, 27 accepted, 1 warning

# a page assembled from the real schemas (27 nodes) then validated twice
python D:/h5/tools/real_page_e2e.py                  # rules ok, schema ok
```

The page is assembled by reading each real `schema.ts` with the package's own TypeScript
reader, synthesizing `config` values per control type, and stacking the nodes vertically.

`Carousel.tplImg` stays a warning: it is a real `config` key that the property panel never
edits, which is why `--upstream` downgrades "config key with no editData entry" to a
warning instead of an error.

## Scaffolding inside the real tree

The scaffold was also run against the real checkout rather than a scratch directory:

```bash
python skills/dooring-dev/scripts/scaffold_component.py \
  --name PriceTag --category base \
  --props "text:text,price:number@0-999,bgColor:color" \
  --out D:/h5/real/h5-Dooring/src/materials
python skills/dooring-dev/scripts/validate_dsl.py \
  --component D:/h5/real/h5-Dooring/src/materials/base/PriceTag
```

It created `index.tsx`, `index.less`, `schema.ts` and `template.ts` under
`base/PriceTag/`, and the component check passed with no errors or warnings. The
registration object it prints is exactly the shape the category `template.ts` expects.

## Still not verified here

- Loading a page into the editor UI (react-grid-layout + antd) and saving it through the
  backend. Everything above is file- and protocol-level.
- `tsc --noEmit` over a scaffolded component inside the upstream project (the checkout has
  no `node_modules`).
- Components from the enterprise `DooringAI` edition, which the brief excludes.