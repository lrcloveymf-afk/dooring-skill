# Testing the three scripts

Three layers, all runnable from the repository root:

| Layer | Command | What it proves |
| --- | --- | --- |
| Unit / CLI | `python -m pytest tests -q` | every script's flags, exit codes and JSON payload |
| Coverage | see below | each script keeps ≥70 % line coverage |
| Triggers | `aigent test skills/dooring-dev` | `skills/dooring-dev/tests.yml` routes the right prompts to this skill |

## pytest

```bash
python -m pytest tests -q
```

The suite spawns each script as a subprocess (the way a user calls it) and only writes
inside its own scratch directory. If `jsonschema` lives in a local wheel directory rather
than site-packages, put that directory on `PYTHONPATH`; on CI plain `pip install` is enough.

Known Windows sandbox quirk: `tmp_path` and `tempfile.mkdtemp` create directories with
mode `0o700`, and the DSH sandbox maps that to an ACL the test subprocesses cannot write
to (`WinError 5`). The `work_dir` fixture therefore uses a plain `mkdir` with the default
mode. This is an environment constraint, not a product behaviour.

## Coverage (≥70 % gate)

`coverage` has to trace subprocesses, so it needs a startup hook on `PYTHONPATH`:

```bash
export COVERAGE_PROCESS_START="$PWD/.coveragerc"
export PYTHONPATH="$PWD/tests/coverage_bootstrap${PYTHONPATH:+:$PYTHONPATH}"
python -m coverage run --source=skills/dooring-dev/scripts -m pytest tests -q
python -m coverage combine
python -m coverage report --fail-under=70
```

`tests/coverage_bootstrap/sitecustomize.py` calls `coverage.process_startup()`, which is
inert unless `COVERAGE_PROCESS_START` is set. The last measured run: 81 % total
(`fetch_dooring_api.py` 91 %, `scaffold_component.py` 81 %, `validate_dsl.py` 79 %).

## Examples

`tests/test_examples.py` re-runs the three walkthroughs in `examples/` from the
repository root — the pages and the scaffolded component included. If an example
stops reproducing, the suite fails before the README goes stale.

## aigent

```bash
aigent validate skills/dooring-dev
aigent check skills/dooring-dev
aigent score skills/dooring-dev
aigent test skills/dooring-dev
```

`aigent` writes its result to stderr. In PowerShell that shows up as a
`NativeCommandError`; judge success by `$LASTEXITCODE`, not by the colour of the text.

## CI status

`.github/workflows/ci.yml` defines three jobs (`skill`, `tests`, `triggers`). They have
**not run on GitHub yet** — the repository has no remote. What was verified locally, and
what was not:

| Checked | How |
| --- | --- |
| Every command the jobs run | Ran the same commands by hand; exit codes and output match |
| `AIGENT_ASSET` URL | `GET` with a `Range` header returns `206` and the asset's final filename |
| Linux tarball layout | The archive contains a single `aigent` entry, so the job's `find`/`chmod`/`GITHUB_PATH` sequence resolves correctly |
| Workflow YAML | Parsed with `PyYAML`: three jobs, expected step order |

Not verified: the GitHub-hosted runner image, cache behaviour, and whether `coverage
combine` keeps its 81 % result on Linux. Expect to touch the install step on the first
push; nothing in the skill depends on it.