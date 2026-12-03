"""Let ``coverage`` trace the script subprocesses the tests spawn.

Inserted on PYTHONPATH only by the coverage run (see docs/testing.md). It is inert unless
``COVERAGE_PROCESS_START`` points at the repo ``.coveragerc``.
"""

import os

if os.environ.get("COVERAGE_PROCESS_START"):
    try:
        import coverage

        coverage.process_startup()
    except ImportError:  # pragma: no cover - coverage is only needed for the report run
        pass