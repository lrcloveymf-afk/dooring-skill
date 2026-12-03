# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.1] - 2026-12-03

### Fixed

- Contract corrected against a real `MrXujiang/h5-Dooring` checkout (see
  `docs/real-run-findings.md`): `editData` is an array whose descriptor lives in the
  component's own `template.ts`; `Select`/`Radio` carry a required `range: [{key,text}]`;
  `placeObj`/`cropRate`/`icons` are optional; `UploadItem.status` is the antd union;
  `Pos` stores `null` for an unset half.
- `validate_dsl.py` gained `--upstream`, reads only top-level keys of each `editData`
  entry, and understands `...baseConfig` spreads.
- `scaffold_component.py` now also writes `template.ts`.

### Verified

- The scaffolded package type-checks inside a real checkout with `node_modules` installed:
  focused `tsc` exits 0, and a whole-project `tsc --noEmit` reports the same 65
  pre-existing errors with and without the new folder.
- The delivered tree carries no machine-specific paths; `tests/conftest.py` reads an
  optional wheel directory from `DOORING_PYLIBS` instead of a hard-coded one.

## [0.1.0] - 2026-12-03

First public cut: the `dooring-dev` Agent Skill, the frozen DSL contract, and
the three scripts that enforce it.

### Added

- `skills/dooring-dev/SKILL.md` — workflow guide for the h5-Dooring editor
  codebase, with English body and Chinese trigger phrases.
- `skills/dooring-dev/references/dooring-dsl.schema.json` — JSON Schema
  (2020-12) for the page DSL, including the `x-confidence` / `x-note`
  annotations that mark every field as verified, likely, or unconfirmed.
- `skills/dooring-dev/references/types/dooring.d.ts` — TypeScript mirror of the
  schema `$defs`, same names, same enums, same required sets.
- `skills/dooring-dev/references/` — `dsl-structure.md`, `component-spec.md`,
  `editdata-types.md`, `api-usage.md`, `recipes.md`.
- `skills/dooring-dev/scripts/validate_dsl.py` — validates a page JSON file or
  a component directory; prints one JSON object and exits 0/1/2.
- `skills/dooring-dev/scripts/scaffold_component.py` — generates
  `index.tsx` / `index.less` / `schema.ts` for a new component plus the
  `template.ts` registration line.
- `skills/dooring-dev/scripts/fetch_dooring_api.py` — opt-in, read-only probe
  for a page hosted by the user; refuses placeholder hosts and `/vip/*` routes.
- `skills/dooring-dev/assets/examples/` — five self-made example pages
  (text, image, carousel, form, chart), all schema-valid.
- `examples/` — three end-to-end walkthroughs with reproducible commands.
- `skills/dooring-dev/tests.yml` — eight routing fixtures for `aigent test`.
- `tests/` — 51 pytest cases; `docs/testing.md` documents the exact commands.
- `docs/upstream-audit.md` — what of the upstream repository was verified
  before any contract was written.
- `docs/conformance-notes.md` — how the skill is scored and corrected against
  the 100-point agent-skill rubric.
- `docs/environment.md` — the machine assumptions behind the numbers above.
- CI: `.github/workflows/ci.yml` with three jobs (agent-skill checks, pytest
  with coverage gate, trigger tests).

### Notes

- The DSL contract targets h5-Dooring master as of 2026-12 (React 16.12,
  umi 3.2.19, Ant Design 4.7). h5-Dooring 0.3.x is the same generation.
- 15 `editableEl.type` values are reachable from the props panel; `FileList`
  and `InteractionData` exist in the interface but not in the UI.
- Page coordinates use a 24-column grid where one grid row is two pixels.
- `tests.yml` lives inside the skill directory because `aigent test` only
  searches there.

[Unreleased]: https://github.com/lrcloveymf-afk/dooring-skill/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/lrcloveymf-afk/dooring-skill/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/lrcloveymf-afk/dooring-skill/releases/tag/v0.1.0