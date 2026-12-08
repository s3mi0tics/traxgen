# scripts/affected_tests.py
"""List every test file a change can break, by following imports backwards (s58-t39).

A change to a module can break any file that imports it, directly or through
other modules, including an import written inside a function. Running only the
changed module's own test misses those (s58-t37, s58-t41).

    uv run python -m scripts.affected_tests            # changes since main
    uv run python -m scripts.affected_tests --base HEAD~1
    uv run python -m scripts.affected_tests --run      # run pytest on the list

Prints one test file per line. Exit 0 on success (with --run: pytest's code).
Exit 2 when git cannot answer. A change to conftest.py, pyproject.toml or a
test fixture lists every test file, since any of them can use it.
"""

from __future__ import annotations

import argparse
import ast
import contextlib
import subprocess
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path

SOURCE_DIRS: tuple[str, ...] = ("traxgen", "scripts", "tests")
# A change to one of these can reach every test without any import showing it.
EVERYTHING_TRIGGERS: tuple[str, ...] = ("pyproject.toml", "uv.lock", "conftest.py")
EVERYTHING_PREFIXES: tuple[str, ...] = ("tests/fixtures/",)


def module_name(path: Path) -> str:
    """Dotted module name of a repo-relative .py path (`a/b/__init__.py` is `a.b`)."""
    parts = list(path.with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def find_sources(root: Path) -> dict[str, Path]:
    """Map dotted module name to its repo-relative path, for every source file."""
    found: dict[str, Path] = {}
    for d in SOURCE_DIRS:
        for p in sorted((root / d).rglob("*.py")):
            rel = p.relative_to(root)
            found[module_name(rel)] = rel
    return found


def imports_of(path: Path, source: str, known: set[str]) -> set[str]:
    """Modules in `known` that this file imports, anywhere in it, functions included.

    `from scripts import x` counts as importing `scripts.x` when that module exists.
    Importing `a.b.c` also imports `a` and `a.b`, which run their `__init__`.
    """
    own = module_name(path)
    package = own if path.name == "__init__.py" else own.rpartition(".")[0]
    wanted: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            wanted.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                up = package.split(".")[: len(package.split(".")) - (node.level - 1)]
                base = ".".join(p for p in (*up, base) if p)
            wanted.add(base)
            wanted.update(f"{base}.{a.name}" for a in node.names)
    hits: set[str] = set()
    for name in wanted:
        parts = name.split(".")
        for i in range(1, len(parts) + 1):
            prefix = ".".join(parts[:i])
            if prefix in known and prefix != own:
                hits.add(prefix)
    return hits


def build_importers(root: Path, sources: dict[str, Path]) -> dict[str, set[str]]:
    """Reverse import graph: module name -> the modules that import it."""
    known = set(sources)
    importers: dict[str, set[str]] = {m: set() for m in known}
    for mod, rel in sources.items():
        text = (root / rel).read_text(encoding="utf-8")
        try:
            deps = imports_of(rel, text, known)
        except SyntaxError:
            continue
        for dep in deps:
            importers[dep].add(mod)
    return importers


def affected_tests(changed: Iterable[str], root: Path) -> list[str]:
    """Test files (repo-relative, sorted) that a change to `changed` can break."""
    changed = list(changed)
    sources = find_sources(root)
    tests = sorted(
        str(p) for p in sources.values() if p.parts[0] == "tests" and p.name.startswith("test_")
    )

    def runs_everything(c: str) -> bool:
        return (
            c in EVERYTHING_TRIGGERS
            or Path(c).name == "conftest.py"
            or c.startswith(EVERYTHING_PREFIXES)
        )

    if any(runs_everything(c) for c in changed):
        return tests
    by_path = {str(p): m for m, p in sources.items()}
    importers = build_importers(root, sources)
    seen: set[str] = set()
    stack = [by_path[c] for c in changed if c in by_path]
    while stack:
        mod = stack.pop()
        if mod in seen:
            continue
        seen.add(mod)
        stack.extend(importers[mod])
    return [t for t in tests if by_path[t] in seen]


def _git(root: Path, *args: str) -> str:
    cmd = ["git", "-C", str(root), *args]
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def changed_files(root: Path, base: str) -> list[str]:
    """Files differing from `base` (merge-base when it resolves), untracked included."""
    with contextlib.suppress(subprocess.CalledProcessError):
        base = _git(root, "merge-base", base, "HEAD").strip() or base
    out = _git(root, "diff", "--name-only", base)
    out += _git(root, "ls-files", "--others", "--exclude-standard")
    return sorted({line for line in out.splitlines() if line})


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", default="main", help="git ref to compare with (default main)")
    ap.add_argument("--run", action="store_true", help="run pytest on the listed files")
    args = ap.parse_args(argv)
    root = Path(__file__).resolve().parent.parent
    try:
        listed = affected_tests(changed_files(root, args.base), root)
    except (subprocess.CalledProcessError, OSError) as exc:
        print(f"affected_tests: git could not answer: {exc}", file=sys.stderr)
        return 2
    if not args.run:
        print("\n".join(listed))
        return 0
    if not listed:
        print("affected_tests: nothing to run")
        return 0
    return subprocess.run([sys.executable, "-m", "pytest", "-q", *listed], cwd=root).returncode


if __name__ == "__main__":
    raise SystemExit(main())
