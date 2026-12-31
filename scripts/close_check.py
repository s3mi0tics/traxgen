# scripts/close_check.py
"""The close's read-back pass, as a script. (s58-t5; `workflow.md` Part 2, close additions.)

Compares the working tree's canonical files with a base commit and prints, per
file, which `##` sections changed and which numerals appear in the changed
lines. It fails when `plan.md` changed but the session log gained no new entry,
because a plan-only change is a close that skipped its log.

The record has two shapes (`workflow.md` Part 1, *The record's two shapes*), and
the folders decide which, as `check-entries.sh shape` reads them. In the files
shape the log is `log.md` (moved there s31), and a new entry is a dated bullet.
In the entries shape the record is one file per entry: every file added, changed
or deleted in `decisions/`, `observations/`, `changes/` or `log/` is read back,
and a new entry is a session's `-outcomes` or `-tail` file new in `log/`.

    uv run python -m scripts.close_check              # base HEAD: run before committing
    uv run python -m scripts.close_check --base REV   # compare against another commit

Exit 0: the checks pass. Exit 1: one failed (the reason is printed). Exit 2: git
could not answer, which is not a pass. Standard library only.

Known limits, stated rather than hidden: a section *renamed* shows as two changed
sections (old name and new), never as unchanged; in the files shape a log entry
counts as new only if its bold header (`- **2026-12-07 (s57 ...):**`) is absent
from the base, and in the entries shape only if its file is, so editing an old
entry passes as an edit and fails the check; numerals are read from added and
removed lines alike, once each, code spans included.
"""

from __future__ import annotations

import argparse
import difflib
import re
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

from scripts.task_check import STATE_PAGES

CANONICAL: tuple[str, ...] = (
    "allostatik/plan.md",
    "allostatik/log.md",
    "allostatik/decisions.md",
    "allostatik/observations.md",
    "allostatik/vision.md",
    "allostatik/knowledge/environment.md",
)
# The entries shape has no old record files; their entries are files in the folders below.
ENTRIES_CANONICAL: tuple[str, ...] = (
    "allostatik/plan.md",
    "allostatik/vision.md",
    "allostatik/knowledge/environment.md",
    *STATE_PAGES,
)
RECORD_FOLDERS: tuple[str, ...] = (
    "allostatik/decisions/",
    "allostatik/observations/",
    "allostatik/changes/",
    "allostatik/log/",
)
PLAN = "allostatik/plan.md"
LOG = "allostatik/log.md"
LOG_FOLDER = "allostatik/log/"

PREAMBLE = "(before the first ## heading)"
ENTRY = re.compile(r"^- \*\*(\d{4}-.+?)\*\*")
# A session's account (`s12-outcomes.md`) or a reopen's (`s12-tail.md`), never a retired
# block (`s12-retired.md`), as `log/README.md` names them.
ENTRY_FILE = re.compile(r"-(outcomes|tail)(-\d+)?\.md$")
STATUS = {"A": "new", "M": "changed", "D": "deleted"}
NUMERAL = re.compile(r"\d[\d,]*(?:\.\d+)?")


class GitError(RuntimeError):
    pass


def entries_shape(root: Path) -> bool:
    """The folders decide, as `check-entries.sh shape` reads them (`workflow.md` Part 1)."""
    return any((root / "allostatik" / d).is_dir() for d in ("decisions", "observations", "log"))


def git_lines(root: Path, *args: str) -> list[str]:
    """One git call's output lines, paths unquoted."""
    r = subprocess.run(
        ["git", "-c", "core.quotePath=false", *args], cwd=root, capture_output=True, text=True
    )
    if r.returncode != 0:
        raise GitError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return [line for line in r.stdout.splitlines() if line]


def record_changes(base: str, root: Path) -> dict[str, str]:
    """Each file in the record's folders that differs from `base`, with git's letter for it.

    Untracked files count as added (`A`): the close runs this before `git add`.
    """
    out: dict[str, str] = {}
    tracked = git_lines(root, "diff", "--name-status", "--no-renames", base, "--", *RECORD_FOLDERS)
    for line in tracked:
        status, path = line.split("\t", 1)
        out[path] = status[0]
    untracked = git_lines(root, "ls-files", "--others", "--exclude-standard", "--", *RECORD_FOLDERS)
    for path in untracked:
        out[path] = "A"
    return dict(sorted(out.items()))


def new_entry_files(changes: dict[str, str]) -> list[str]:
    """Session entries added to `log/` since the base; an edit or a retired block is not one."""
    return [
        path
        for path, status in changes.items()
        if status == "A" and path.startswith(LOG_FOLDER) and ENTRY_FILE.search(path)
    ]


def git_show(base: str, path: str, cwd: Path) -> str:
    """The file at `base`; empty if it did not exist there."""
    r = subprocess.run(
        ["git", "show", f"{base}:{path}"], cwd=cwd, capture_output=True, text=True
    )
    if r.returncode == 0:
        return r.stdout
    if "exists on disk, but not in" in r.stderr or "does not exist" in r.stderr:
        return ""
    raise GitError(f"git show {base}:{path}: {r.stderr.strip()}")


def sections_of(lines: Sequence[str]) -> list[str]:
    """For each line, the `##` heading it sits under (fenced code is not a heading)."""
    out: list[str] = []
    current = PREAMBLE
    fenced = False
    for line in lines:
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced and line.startswith("## "):
            current = line[3:].strip()
        out.append(current)
    return out


class FileDiff:
    def __init__(self, old: str, new: str) -> None:
        old_lines, new_lines = old.splitlines(), new.splitlines()
        old_sec, new_sec = sections_of(old_lines), sections_of(new_lines)
        self.added: list[str] = []
        self.removed: list[str] = []
        self.sections: list[str] = []
        sm = difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            self.removed += old_lines[i1:i2]
            self.added += new_lines[j1:j2]
            for s in old_sec[i1:i2] + new_sec[j1:j2]:
                if s not in self.sections:
                    self.sections.append(s)
        self.old_lines = old_lines

    @property
    def changed(self) -> bool:
        return bool(self.added or self.removed)

    def numerals(self) -> list[str]:
        seen: list[str] = []
        for line in self.added + self.removed:
            for n in NUMERAL.findall(line):
                n = n.rstrip(",")
                if n not in seen:
                    seen.append(n)
        return seen


def new_log_entries(diff: FileDiff) -> list[str]:
    """Added dated entries whose bold header is not already in the base."""
    old_headers = {m.group(1) for ln in diff.old_lines if (m := ENTRY.match(ln))}
    out = []
    for ln in diff.added:
        m = ENTRY.match(ln)
        if m and m.group(1) not in old_headers:
            out.append(m.group(1))
    return out


def diff_of(base: str, rel: str, root: Path) -> FileDiff:
    """The file at `base` against the working tree; absent on either side reads as empty."""
    path = root / rel
    return FileDiff(git_show(base, rel, root), path.read_text() if path.exists() else "")


def report(rel: str, d: FileDiff, status: str = "") -> None:
    """Print one file's line, then its changed sections and its numerals."""
    if not d.changed:
        print(f"  {rel}: unchanged")
        return
    print(f"  {rel}: {status + ', ' if status else ''}+{len(d.added)} -{len(d.removed)} lines")
    for s in d.sections:
        print(f"    section: {s}")
    nums = d.numerals()
    if nums:
        print(f"    numerals ({len(nums)}): {' '.join(nums)}")


def run(base: str, root: Path) -> int:
    in_folders = entries_shape(root)
    files = ENTRIES_CANONICAL if in_folders else CANONICAL
    diffs = {rel: diff_of(base, rel, root) for rel in files}
    changes = record_changes(base, root) if in_folders else {}

    print(f"close_check against {base}")
    for rel, d in diffs.items():
        report(rel, d)
    if in_folders:
        for folder in RECORD_FOLDERS:
            inside = [rel for rel in changes if rel.startswith(folder)]
            if not inside:
                print(f"  {folder}: unchanged")
            for rel in inside:
                report(rel, diff_of(base, rel, root), STATUS.get(changes[rel], changes[rel]))

    failures: list[str] = []
    if in_folders:
        entries = new_entry_files(changes)
        missing = (
            f"plan.md changed but {LOG_FOLDER} gained no new session entry file "
            "(an -outcomes or -tail file; an edit to an old entry or a retired block "
            "does not count)"
        )
    else:
        entries = new_log_entries(diffs[LOG])
        missing = (
            "plan.md changed but log.md gained no new dated session entry "
            "(an edit to an old entry does not count)"
        )
    if diffs[PLAN].changed and not entries:
        failures.append(missing)
    if entries:
        print(f"  new log entries: {len(entries)}")
    if failures:
        for f in failures:
            print(f"FAIL: {f}")
        return 1
    print("PASS close_check")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", default="HEAD", help="commit to compare against (default HEAD)")
    args = ap.parse_args(argv)
    try:
        top = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True
        )
        if top.returncode != 0:
            raise GitError(top.stderr.strip())
        return run(args.base, Path(top.stdout.strip()))
    except GitError as e:
        print(f"UNRUNNABLE: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
