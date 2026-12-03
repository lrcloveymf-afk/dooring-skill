"""Shared fixtures for the dooring-dev script tests.

The three scripts only use the standard library, except ``validate_dsl.py --schema`` which
needs ``jsonschema``. CI installs it from PyPI; on a machine where it lives in a local
wheel directory, point ``PYTHONPATH`` there before running the suite.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "dooring-dev" / "scripts"
EXAMPLES = ROOT / "skills" / "dooring-dev" / "assets" / "examples"

LOCAL_PYLIBS = Path(os.environ["DOORING_PYLIBS"]) if os.environ.get("DOORING_PYLIBS") else None

if LOCAL_PYLIBS and LOCAL_PYLIBS.is_dir() and str(LOCAL_PYLIBS) not in sys.path:
    sys.path.insert(0, str(LOCAL_PYLIBS))
    existing = os.environ.get("PYTHONPATH", "")
    os.environ["PYTHONPATH"] = str(LOCAL_PYLIBS) + (os.pathsep + existing if existing else "")
os.environ.setdefault("PYTHONIOENCODING", "utf-8")


def run_script(name: str, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    """Run one of the three scripts with the interpreter running the tests."""
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(cwd) if cwd else None,
    )


@pytest.fixture()
def script_runner():
    return run_script


@pytest.fixture()
def work_dir():
    """A scratch directory.

    Not ``tmp_path``: pytest (and ``tempfile.mkdtemp``) create it with mode 0o700, and
    the DSH Windows sandbox turns that into an ACL that refuses writes from the test
    subprocesses (``WinError 5``). A plain ``mkdir`` keeps the inherited ACL.
    """
    path = Path(tempfile.gettempdir()) / f"dooring-test-{uuid.uuid4().hex[:10]}"
    path.mkdir()
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


@pytest.fixture()
def examples_dir() -> Path:
    return EXAMPLES


@pytest.fixture()
def has_jsonschema() -> bool:
    import importlib.util

    return importlib.util.find_spec("jsonschema") is not None