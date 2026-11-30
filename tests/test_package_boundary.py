"""The library never imports the scripts: scripts call traxgen, never the other way (s54).

Path: traxgen/tests/test_package_boundary.py
"""

from __future__ import annotations

import re
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent.parent / "traxgen"
IMPORTS_SCRIPTS = re.compile(r"^\s*(from\s+scripts[.\s]|import\s+scripts\b)", re.MULTILINE)


def test_no_module_under_traxgen_imports_scripts() -> None:
    sources = sorted(PACKAGE.rglob("*.py"))
    assert sources
    offenders = [p.name for p in sources if IMPORTS_SCRIPTS.search(p.read_text())]
    assert offenders == []


def test_the_scan_would_catch_one() -> None:
    assert IMPORTS_SCRIPTS.search("x = 1\nfrom scripts.probe_two_marbles import placements\n")
    assert IMPORTS_SCRIPTS.search("    import scripts\n")
    assert not IMPORTS_SCRIPTS.search("from scriptsy import x\n# see scripts/foo.py\n")
