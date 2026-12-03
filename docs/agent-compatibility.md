# Using dooring-dev from other agents

`dooring-skill` is an **Agent Skill**, not a DSH plugin. A DSH plugin is a Node
package with a `package.json`, a `cordis.patch.yml` and a bundle manifest; this
repository has none of those and is not meant to. Installation therefore means
*putting the files where an agent already looks*, which is what
`scripts/install_skill.py` does.

There are three installation shapes:

| shape | who reads it | what gets installed |
| --- | --- | --- |
| skill directory | agents with a skill loader | `skills/dooring-dev/` (SKILL.md, references, scripts, assets) |
| rule file | agents with project rules | one marked block in the agent's rules file |
| `AGENTS.md` | agents that read the repo-level convention | one marked block in `AGENTS.md` |

The skill directory is the full experience: workflows, references, and the three
scripts. Rule files and `AGENTS.md` carry the hard rules, the validator commands
and pointers back to the skill; they are a fallback for agents that do not load
skill bundles.

## Matrix

| agent | project location | user location | install |
| --- | --- | --- | --- |
| DeepSeek Harness (DSH) | `.agents/skills/dooring-dev/` (also `.dsh/skills/`) | `~/.agents/skills/` (also `~/.dsh/skills/`) | `python scripts/install_skill.py --agent dsh` |
| Claude Code | `.claude/skills/dooring-dev/` | `~/.claude/skills/` | `python scripts/install_skill.py --agent claude-code` |
| Codex | `AGENTS.md` | `~/.codex/AGENTS.md` | `python scripts/install_skill.py --agent codex` |
| Cursor | `.cursor/rules/dooring.mdc` | — | `python scripts/install_skill.py --agent cursor` |
| Windsurf | `.windsurf/rules/dooring.md` | — | `python scripts/install_skill.py --agent windsurf` |
| Cline | `.clinerules/dooring.md` | — | `python scripts/install_skill.py --agent cline` |
| GitHub Copilot | `.github/copilot-instructions.md` | — | `python scripts/install_skill.py --agent copilot` |
| Gemini CLI | `GEMINI.md` | — | `python scripts/install_skill.py --agent gemini` |
| anything else | `AGENTS.md` | — | copy `AGENTS.md` or the rendered block |

`--scope user` selects the user location where one exists; `--dry-run` prints the
target without writing; `--agent all` installs every adapter.

## Why this shape works

* **DSH** discovers `SKILL.md` directories without any packaging. The load order is
  `.dsh/skills` → `.agents/skills` → configured dirs → `~/.dsh/skills` →
  `~/.agents/skills`. Verified in this repository: copying `skills/dooring-dev`
  into `<project>/.agents/skills/` made `dooring-dev` appear in the running
  session's skill catalog immediately, with no plugin install step.
* **Claude Code** uses the same skill format under `.claude/skills/`.
* **Cursor / Windsurf / Cline / Copilot / Gemini** read a rules or instructions
  file. The generated blocks follow each tool's frontmatter convention: Cursor
  needs `description`, `globs` and `alwaysApply` in `.mdc`; Windsurf needs
  `trigger: model_decision`.
* **Codex and others** read `AGENTS.md` at the project root.

## Keeping the copies in sync

Every platform file is rendered from one template, `adapters/_core.md`:

```sh
python scripts/render_adapters.py          # rewrite all adapter files
python scripts/render_adapters.py --check  # fail if a checked-in copy drifted
```

CI runs the `--check` form, so a rule change cannot land in only one adapter.

## Marked blocks

Rule-file installs are idempotent: the managed region is delimited by

```html
<!-- dooring-skill:start -->
...
<!-- dooring-skill:end -->
```

Re-running the installer replaces that region in place and leaves the rest of the
file untouched. For Markdown-with-frontmatter files the frontmatter is kept as
the first bytes of the file, outside the managed block, because Cursor and
Windsurf only parse frontmatter at the very top.

## Limits

* A rule file is a prompt instruction, not a loader. The agent may ignore it, and
  nothing enforces the trigger phrases the way a skill catalog does.
* The generated adapters are English-first with Chinese trigger words; they do not
  reproduce the full references.
* `aigent` (the skill linter used here) can also assemble a Claude Code plugin
  with `aigent build skills/ --output dist`. That output is a build artifact and
  is not committed; use it only if a target needs the plugin form.
* DSH plugin installation (`plugin_manager install_bundle`) does not apply: this
  repository is not a bundle and should not be installed as one.