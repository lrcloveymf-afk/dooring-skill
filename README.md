# dooring-skill

An Agent Skill for working on [h5-Dooring](https://github.com/MrXujiang/h5-Dooring)
codebases: the page DSL, the component contract, and three scripts that refuse
to let a hallucinated field through.

This is a reference implementation of a *domain* Agent Skill — the kind that
encodes a specific codebase's invariants rather than a generic procedure. It
targets developers and coding agents (Claude Code, Codex, Cursor, or anything
that reads `SKILL.md`) who need to add components to h5-Dooring or generate
pages for it without breaking the editor.

[中文说明](README.zh-CN.md)

## Quick start

### Option A — let your AI assistant install it

Open your project in Claude Code, Codex, Cursor, Cline, Copilot, Gemini CLI or DSH,
then paste this message:

> Install the `dooring-dev` skill from
> https://github.com/lrcloveymf-afk/dooring-skill into this project, then prove it
> works. Steps:
> 1. `git clone --depth 1 https://github.com/lrcloveymf-afk/dooring-skill`
>    (Windows: clone to `%TEMP%\dooring-skill`).
> 2. From the cloned repo, run
>    `python scripts/install_skill.py --agent all --project <this project>`.
>    If you are not sure which agent you are, `--agent all` is correct: it only
>    writes the rule files this project is missing.
> 3. Run the self-check and show me the output:
>    `python skills/dooring-dev/scripts/validate_dsl.py --input skills/dooring-dev/assets/examples/01-text.json`
>    A healthy result starts with `{"ok": true`.
> 4. Tell me where it installed and whether the self-check passed.

Then just ask for what you want, in plain language:

- “Generate an h5-Dooring signup page with a title, a carousel and a form.”
- “Add a coupon-card component under `src/materials/base/`.”

### Option B — three commands by hand

```bash
git clone --depth 1 https://github.com/lrcloveymf-afk/dooring-skill /tmp/dooring-skill
cd /tmp/dooring-skill
python scripts/install_skill.py --agent all --project /path/to/your/h5-Dooring
```

Verify it without touching the network:

```bash
python skills/dooring-dev/scripts/validate_dsl.py \
  --input skills/dooring-dev/assets/examples/01-text.json
# {"ok": true, "errors": [], "warnings": []}
```

| If you use | It reads | One-agent install |
| --- | --- | --- |
| DeepSeek Harness | `.agents/skills/` | `--agent dsh` |
| Claude Code | `.claude/skills/` | `--agent claude-code` |
| Codex | `AGENTS.md` | `--agent codex` |
| Cursor | `.cursor/rules/dooring.mdc` | `--agent cursor` |
| Windsurf | `.windsurf/rules/dooring.md` | `--agent windsurf` |
| Cline | `.clinerules/dooring.md` | `--agent cline` |
| GitHub Copilot | `.github/copilot-instructions.md` | `--agent copilot` |
| Gemini CLI | `GEMINI.md` | `--agent gemini` |

Python 3.9+ is the only requirement. `--schema` additionally needs `jsonschema`
(`pip install jsonschema`); everything else is standard library.

## What this is

- A **skill** (`skills/dooring-dev/`) that tells an agent when the task is
  h5-Dooring work, what the DSL looks like, and which scripts to run.
- A **frozen contract**: a JSON Schema (2020-12) plus a TypeScript mirror, with
  every field annotated by how strongly it was verified.
- Three **scripts**: validate a page or a component, scaffold a new component,
  and (opt-in) probe a page the user hosts.
- **Evidence** that the contract holds: 51 tests, a 15-value type table, and
  five example pages that were generated, not scraped.

## What this is not

It is not [DooringAI](https://dooringai.vip/), the official hosted AI page
builder. The two share a name and nothing else:

| | DooringAI (official) | this repository |
| --- | --- | --- |
| Form | Hosted product with an AI chat panel | Agent Skill files you install locally |
| Runs where | Their cloud, against their editor | Your agent, against your h5-Dooring checkout |
| Output | Pages published by the service | Code changes, page JSON, component files you commit |
| Depends on | The vendor's backend | Nothing; the scripts are standard-library Python |
| Licence | Commercial | MIT |

## Compatibility

| Component | Version the contract was verified against |
| --- | --- |
| h5-Dooring | master, 2026-12 (`0.3.x` generation) |
| React | 16.12 (no hooks-only components; no React 17/18 semantics) |
| umi | 3.2.19 (`umi-plugin-keep-alive`-style routing) |
| Ant Design | 4.7 |
| TypeScript | 4.0.2 (no template literal `as const` idioms from 4.5+) |

The contract still describes h5-Dooring roughly as it was in 2024 — the editor
has not changed its DSL in that window — but that is an inference, not a test.
See *Limitations*.

## Install into an agent

This is an Agent Skill, not a plugin bundle: there is no `package.json` and no
`cordis.patch.yml` to install. Put the files where the agent already looks. The
installer knows the locations:

```bash
python scripts/install_skill.py --agent dsh          # <project>/.agents/skills/
python scripts/install_skill.py --agent claude-code  # <project>/.claude/skills/
python scripts/install_skill.py --agent cursor       # <project>/.cursor/rules/
python scripts/install_skill.py --agent codex        # <project>/AGENTS.md
python scripts/install_skill.py --agent all --dry-run
```

`--scope user` installs to the home-level location where one exists.

| Agent | Reads | Notes |
| --- | --- | --- |
| DeepSeek Harness | `.agents/skills/` or `.dsh/skills/` | native skill loader; verified in this repo |
| Claude Code | `.claude/skills/` | same skill format |
| Codex | `AGENTS.md` | fallback instructions file |
| Cursor | `.cursor/rules/*.mdc` | adapter with `globs` + `alwaysApply` |
| Windsurf | `.windsurf/rules/*.md` | adapter with `trigger: model_decision` |
| Cline | `.clinerules/*.md` | adapter |
| GitHub Copilot | `.github/copilot-instructions.md` | adapter |
| Gemini CLI | `GEMINI.md` | adapter |

Adapters are rendered from one template (`adapters/_core.md`) and CI checks that
they have not drifted. Full rationale and evidence: [`docs/agent-compatibility.md`](docs/agent-compatibility.md).

The skill references its own `references/` and `scripts/` by relative path, so
install it as a directory, not as a single file.

## Repository layout

```
skills/dooring-dev/
  SKILL.md                 # frontmatter + workflow (body under 500 lines)
  references/
    dooring-dsl.schema.json  # the contract, 2020-12
    dsl-structure.md         # the same thing for humans
    component-spec.md        # adding a component
    editdata-types.md        # the 15 prop-panel types and their payloads
    api-usage.md             # what the editor calls, and what it does not
    recipes.md               # worked examples
    types/dooring.d.ts       # mirror of the schema $defs
  assets/examples/         # five self-made, schema-valid pages
  scripts/
    validate_dsl.py
    scaffold_component.py
    fetch_dooring_api.py
  tests.yml                # trigger routing fixtures (aigent test)
adapters/                  # per-agent rule files, rendered from _core.md
scripts/
  render_adapters.py       # rebuild adapters/ and AGENTS.md; --check for CI
  install_skill.py         # install into an agent's discovery location
AGENTS.md                  # repo-level entry point for non-skill agents
tests/                     # pytest suite for the scripts and adapters
examples/                  # three end-to-end walkthroughs
docs/                      # audit, conformance, environment, agent compatibility
```

## The contract in 60 seconds

A page is one object with `pageConfig` and `tpl`:

```json
{
  "pageConfig": {
    "title": "Signup", "tpl": "h5", "status": "published",
    "user": { "name": "", "avatar": "" },
    "publishTime": "2026-12-03 10:00:00",
    "publishId": "p_001", "bgImage": "", "bgColor": "#fff"
  },
  "tpl": [{
    "id": "t1", "item": { "type": "Text", "config": { "text": "Hello" } },
    "point": { "i": "t0.0", "x": 4, "y": 2, "w": 16, "h": 4 },
    "status": "inToCanvas",
    "category": "base",
    "editableEl": [{ "key": "text", "name": "文本内容", "type": "Text" }]
  }]
}
```

Five invariants that bite every agent at least once:

1. `editableEl` is the serialised name of `editData` — same array, different key.
2. Every `editableEl[].key` must exist in `config`, and the union of keys must
   equal `config`'s keys — no orphan control, no hidden prop.
3. `point.h` must equal `item.h`, and `point.x + point.w` must not exceed 24.
4. `editableEl[].type` is one of 15 values, not the 17 that appear in the
   interface (the prop panel cannot produce `FileList` or `InteractionData`).
5. One canvas row is two pixels: `h: 40` is about 190px tall.

The full list is in `references/dsl-structure.md`; the schema annotates each
field with `x-confidence`.

## Scripts

All three print a single JSON object to stdout and use exit code 0 (ok),
1 (errors), 2 (bad usage or a refused request).

```bash
# Validate a page
python skills/dooring-dev/scripts/validate_dsl.py --input page.json --schema

# Validate a component directory
python skills/dooring-dev/scripts/validate_dsl.py --component src/materials/base/MyCard

# Scaffold a component plus the registration snippet
python skills/dooring-dev/scripts/scaffold_component.py \
  --name CouponCard --category base \
  --props "title:text,amount:number@0-999,code:text" \
  --out src/materials

# Probe a page the user hosts (refuses placeholders and /vip/*)
python skills/dooring-dev/scripts/fetch_dooring_api.py \
  --base-url https://example.com --path /api/v0/visible/my-page
```

`fetch_dooring_api.py` never sends credentials and refuses `POST` unless
`--confirm-write` is passed and the path is one of the four editor write
routes.

## Examples

`examples/` walks through three tasks end to end, each with the commands and
the expected JSON:

1. **Generate a page** — carousel plus signup form, validated against the schema.
2. **Add a component** — scaffold, validate, and register `CouponCard`.
3. **Repair a page** — start from a page that fails validation and fix each
   reported error.

## Verification

Numbers from the last local run (Windows 11, Python 3.13):

| Check | Result |
| --- | --- |
| `aigent validate skills/dooring-dev` | ok |
| `aigent score skills/dooring-dev` | **100/100** (structural 60, quality 40) |
| `aigent test skills/dooring-dev` | **8/8** queries routed correctly |
| `pytest tests` | **51 passed** |
| coverage over `skills/dooring-dev/scripts` | **81%** (gate: 70%) |
| schema examples | 5/5 pass, 12/12 negative cases rejected |

The CI workflow runs the same three checks on Ubuntu. The skill score is
re-checked against a floor of 85, not 100, so that a wording fix cannot fail
the build.

## Design decisions worth knowing

- **Two layers of validation.** JSON Schema handles structure, enums, and
  bounds; the scripts handle what schema cannot express — that `config` keys
  equal `editableEl` names, that values match their declared control type, that
  ids are unique, and that a page is not empty. The split is documented in
  `docs/conformance-notes.md`.
- **`tests.yml` lives inside the skill.** `aigent test` only searches the skill
  directory; a root-level file is silently ignored.
- **Trigger fixtures are `weak`.** The scorer is a word-overlap heuristic
  (0.5 description + 0.3 triggers + 0.2 name). Forcing `strong` would mean
  stuffing the description with keywords, which inflates the score without
  making the routing better. The skill still scores 100 because description,
  triggers, and name are all genuinely present.
- **No upstream text.** h5-Dooring is GPL-3.0; every sentence here was written
  from reading the source, and the audit in `docs/upstream-audit.md` records
  what was read and when.

## Limitations

- **Not exercised inside the live editor.** The contract was checked against a real
  checkout of the upstream sources (`docs/real-run-findings.md`: all 27 component packages
  accepted, a 27-node page assembled from the real schemas validates), but no page was
  loaded in the running editor UI or saved through the backend. If the editor accepts a
  page these scripts reject, the scripts are wrong.
- **The example pages are invented.** They are structurally valid and were
  validated, but none was rendered by h5-Dooring itself.
- **Upstream may have moved.** The audit is dated 2026-12 and points at a
  commit range; re-run `docs/upstream-audit.md`'s checks before trusting a
  newer master.
- **Only Windows was tested locally.** CI covers Ubuntu; nothing was verified
  on macOS.
- **`fetch_dooring_api.py` is a probe, not a client.** It does not refresh
  tokens, follow `/vip/*`, or write anything except the four editor routes
  behind `--confirm-write`.

## Licence

MIT — see [LICENSE](LICENSE). h5-Dooring itself is GPL-3.0 and is not
distributed, vendored, or copied here.

## Acknowledgements

The DSL shape was mapped by reading the h5-Dooring source; the scoring rubric
is from https://github.com/wkusnierczyk/aigent (Apache-2.0). Errors in the
mapping are ours.