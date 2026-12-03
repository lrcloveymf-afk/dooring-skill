# Example 3 — Repair a page that fails validation

**Request (zh):** "这个页面导不进去，帮我看看哪里不对。"

**Request (en):** "This page will not import — find what is wrong."

## What the agent is expected to do

1. Run the validator first, never eyeball the JSON:

   ```bash
   python skills/dooring-dev/scripts/validate_dsl.py --input examples/03-repair-page/broken-page.json
   ```

2. Fix each error it reports, in the order given. `broken-page.json` fails with
   five errors, each one a different class of mistake:

   | `code` | What is wrong | Fix |
   | --- | --- | --- |
   | `config-mismatch` | `config.title` exists with no matching `editableEl[].key` | delete the prop, or add a control for it |
   | `h-mismatch` | `item.h` is 82, `point.h` is 80 | make both 82 |
   | `unknown-editable-type` | `editableEl[].type: "FileList"` | use one of the 15 panel types (a `DataList` or an `Upload`) |
   | `config-mismatch` | `editableEl` declares `extra` but `config` has no value | remove the control |
   | `duplicate-point-i` | two nodes share `point.i: "x-0"` | give the second node its own key |

3. Re-run the validator until it prints `"ok": true`.

`fixed-page.json` in this directory is the result.

## Reproduce

```bash
python skills/dooring-dev/scripts/validate_dsl.py --input examples/03-repair-page/broken-page.json
# exit 1, five errors

python skills/dooring-dev/scripts/validate_dsl.py --input examples/03-repair-page/fixed-page.json
# {"ok": true, "errors": [], "warnings": []}, exit 0
```

## Why the validator and not the editor

The editor reports one error at a time, usually as a silent drop of the node
that failed to parse. The validator reports every independent error in one
pass with a JSON path — which is also the path an agent needs in order to
patch the file without rewriting it.