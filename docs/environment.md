# Environment assumptions

These are the versions behind the numbers in `docs/testing.md` and
`docs/real-run-findings.md`. Nothing here is required to *use* the skill — the three
scripts run on any Python 3.9+ with a standard library.

| Component | Version used | Needed for |
| --- | --- | --- |
| Python | 3.13 (scripts target 3.9+) | Everything |
| `jsonschema` | 4.x | `validate_dsl.py --schema` only; optional |
| `PyYAML` | 6.x | Parsing `.github/workflows/ci.yml` in the test suite only |
| `pytest` / `coverage` | 9.x / 7.x | `tests/` and the coverage gate |
| `aigent` | 0.7.1 | Frontmatter checks, scoring, trigger tests (`aigent test`) |
| h5-Dooring | `master` as of 2026-12 | Source of the DSL contract; React 16.12, umi 3.2.19, AntD 4.7 |

## Installing without network access

CI gets everything from PyPI. On a machine with no egress, install the wheels by hand
and point `PYTHONPATH` at them:

```bash
python install_wheels.py <target-dir> jsonschema pytest coverage pyyaml
PYTHONPATH=<target-dir> python -m pytest tests
```

The scripts themselves never import a third-party package at runtime unless you ask for
`--schema`.