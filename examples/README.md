# Examples

Three end-to-end walkthroughs. Each directory contains the request, the files
an agent should produce, and the exact commands that reproduce the result.

| # | Directory | Task | Ends with |
| --- | --- | --- | --- |
| 1 | [01-generate-page](01-generate-page/) | Build a signup page from a chat request | `validate_dsl.py` → `ok` |
| 2 | [02-add-component](02-add-component/) | Add a `CouponCard` component | `validate_dsl.py --component` → `ok` |
| 3 | [03-repair-page](03-repair-page/) | Fix a page that fails to import | five reported errors → `ok` |

These are demonstrations, not fixtures: the pytest suite tests the scripts with
its own temporary directories, and `tests/test_examples.py` additionally
re-runs each walkthrough here so the examples cannot silently rot.

The five pages in `skills/dooring-dev/assets/examples/` are different — those
ship inside the skill as reference page shapes and are validated by
`tests/test_validate_dsl.py`.

## Run all three from the repository root

```bash
python skills/dooring-dev/scripts/validate_dsl.py --input examples/01-generate-page/page.json
python skills/dooring-dev/scripts/validate_dsl.py --component examples/02-add-component/src/materials/base/CouponCard
python skills/dooring-dev/scripts/validate_dsl.py --input examples/03-repair-page/fixed-page.json
```

All three must print `"ok": true` and exit `0`. On Windows, add `-X utf8`
after `python`.