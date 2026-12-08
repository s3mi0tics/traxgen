# tests/test_affected_tests.py
"""scripts.affected_tests lists every test a change can break."""

from __future__ import annotations

import time
from pathlib import Path

from scripts.affected_tests import affected_tests

REPO = Path(__file__).resolve().parent.parent


def _tree(tmp_path: Path, files: dict[str, str]) -> Path:
    for rel, text in files.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    return tmp_path


def test_piece_timing_change_lists_importing_tests_on_real_repo() -> None:
    """s58-t26's case: tests that reach piece_timing through other scripts are listed."""
    start = time.monotonic()
    listed = affected_tests(["scripts/piece_timing.py"], REPO)
    assert time.monotonic() - start < 10
    for t in (
        "tests/test_piece_timing.py",
        "tests/test_probe_race.py",
        "tests/test_race_result.py",
    ):
        assert t in listed


def test_function_level_import_and_transitive_chain(tmp_path: Path) -> None:
    root = _tree(
        tmp_path,
        {
            "traxgen/__init__.py": "",
            "traxgen/core.py": "X = 1\n",
            "scripts/mid.py": "def f():\n    from traxgen import core\n    return core.X\n",
            "tests/__init__.py": "",
            "tests/test_a.py": "import scripts.mid\n",
            "tests/test_b.py": "X = 1\n",
        },
    )
    assert affected_tests(["traxgen/core.py"], root) == ["tests/test_a.py"]


def test_from_package_import_module_is_the_submodule(tmp_path: Path) -> None:
    root = _tree(
        tmp_path,
        {
            "traxgen/__init__.py": "",
            "scripts/one.py": "",
            "scripts/two.py": "",
            "tests/test_a.py": "from scripts import one\n",
            "tests/test_b.py": "from scripts import two\n",
        },
    )
    assert affected_tests(["scripts/one.py"], root) == ["tests/test_a.py"]


def test_changed_test_file_lists_itself_and_conftest_lists_all(tmp_path: Path) -> None:
    root = _tree(
        tmp_path,
        {"traxgen/__init__.py": "", "tests/test_a.py": "", "tests/test_b.py": ""},
    )
    assert affected_tests(["tests/test_a.py"], root) == ["tests/test_a.py"]
    assert affected_tests(["tests/conftest.py"], root) == ["tests/test_a.py", "tests/test_b.py"]
