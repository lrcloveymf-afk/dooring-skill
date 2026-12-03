# Contributing

Thanks for taking the time to improve the h5-Dooring Agent Skill. This repository
is small and deliberately boring: one skill, one contract, three scripts, and
the tests that keep them honest.

## Before you start

Open an issue first for anything larger than a typo or a single reference
correction. The DSL contract is versioned behaviour — silently changing it
breaks every agent that has learned the old shape.

## Environment

- Python 3.11 or newer (CI runs 3.11; the author's machine runs 3.13).
- `pytest` and `coverage` for the test suite.
- [`aigent`](https://github.com/wkusnierczyk/aigent) 0.7.1 for the skill checks.
  The CI workflow downloads the release binary; locally, any 0.7.x build works.

```bash
python -m pip install pytest coverage jsonschema
```

Nothing in `skills/` may import a third-party package: the three scripts are
standard-library only so that they run inside an agent sandbox without an
install step.

## The three places that must agree

The DSL contract lives in three files. If you change one, change all three in
the same commit:

| Layer | File |
| --- | --- |
| Machine contract | `skills/dooring-dev/references/dooring-dsl.schema.json` |
| Type mirrors | `skills/dooring-dev/references/types/dooring.d.ts` |
| Human reference | `skills/dooring-dev/references/dsl-structure.md` and `editdata-types.md` |

`tests/test_validate_dsl.py` asserts that the schemas' `$defs` names and
`editableType` enum values match the `d.ts` type names; a mismatch fails CI.

### Marking confidence

Every fact that came from reading the upstream source carries `x-confidence`:

- `high` — read in the source and reproducible.
- `medium` — inferred from source or docs, not exercised in the editor.
- `low` — reported by users or docs only; do not build on it.

If you cannot confirm a field, say `unconfirmed` in prose (and `low` in the
schema) rather than inventing a shape. The upstream audit in
`docs/upstream-audit.md` records how each claim was verified.

## Local checks (same commands as CI)

```bash
# 1. Agent-skill checks
aigent validate skills/dooring-dev
aigent check skills/dooring-dev
aigent score skills/dooring-dev          # must stay at or above 85

# 2. Truth-table tests and coverage
coverage run --source=skills/dooring-dev/scripts -m pytest tests
coverage report --fail-under=70

# 3. Trigger routing fixtures
aigent test skills/dooring-dev           # eight queries must pass
```

On Windows, prefix the Python invocations with `-X utf8`: the scripts read and
write UTF-8 explicitly, but the standard library still opens several files with
the locale encoding.

## Adding a component template

1. Read `references/component-spec.md` and match an existing component in
   `src/materials/` rather than inventing a structure.
2. Add a fixture under `tests/fixtures/` if the shape is new.
3. Keep `editData` and `config` key-identical — `validate_dsl.py --component`
   treats a mismatch as an error, not a warning.
4. Do not reuse any of the 25 upstream type names; `scaffold_component.py`
   refuses collisions for the same reason.

## Commit messages

Conventional Commits, scoped to the milestone that produced the change:

```
feat(m2): add editData type table
fix(m3): accept "editData:" followed by a newline
docs(m4): document the coverage bootstrap
```

## Certificate of origin

By contributing you agree that your contribution is licensed under the MIT
License of this repository and that you wrote it yourself or it came from a
source whose licence permits inclusion here. Do not copy files from the
h5-Dooring upstream (GPL-3.0) into this repository.