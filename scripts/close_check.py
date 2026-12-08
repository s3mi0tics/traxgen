# scripts/close_check.py
"""The close's read-back pass, as a script. (s58-t5; `workflow.md` Part 2, close additions.)

Compares the working tree's canonical files with a base commit and prints, per
file, which `##` sections changed and which numerals appear in the changed
lines. It fails when `plan.md` changed but `log.md` gained no new dated session
entry: the session log lives in `log.md` (moved s31), so a plan-only change is a
close that skipped its log.

    uv run python -m scripts.close_check              # base HEAD: run before committing
    uv run python -m scripts.close_check --base REV   # compare against another commit

Exit 0: the checks pass. Exit 1: one failed (the reason is printed). Exit 2: git
could not answer, which is not a pass. Standard library only.

Known limits, stated rather than hidden: a section *renamed* shows as two changed
sections (old name and new), never as unchanged; a log entry counts as new only
if its bold header (`- **2026-12-07 (s57 ...):**`) is absent from the base, so
editing an old entry's body passes as an edit and fails the check; numerals are
read from added and removed lines alike, once each, code spans included.
"""

from __future__ import annotations

import argparse
import difflib
import re
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

CANONICAL: tuple[str, ...] = (
    "allostatik/plan.md",
    "allostatik/log.md",
    "allostatik/decisions.md",
    "allostatik/observations.md",
    "allostatik/vision.md",
    "allostatik/knowledge/environment.md",
)
PLAN = "allostatik/plan.md"
LOG = "allostatik/log.md"

PREAMBLE = "(before the first ## heading)"
ENTRY = re.compile(r"^- \*\*(\d{4}-.+?)\*\*")
NUMERAL = re.compile(r"\d[\d,]*(?:\.\d+)?")


class GitError(RuntimeError):
    pass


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


def run(base: str, root: Path) -> int:
    diffs: dict[str, FileDiff] = {}
    for rel in CANONICAL:
        path = root / rel
        new = path.read_text() if path.exists() else ""
        diffs[rel] = FileDiff(git_show(base, rel, root), new)

    print(f"close_check against {base}")
    for rel, d in diffs.items():
        if not d.changed:
            print(f"  {rel}: unchanged")
            continue
        print(f"  {rel}: +{len(d.added)} -{len(d.removed)} lines")
        for s in d.sections:
            print(f"    section: {s}")
        nums = d.numerals()
        if nums:
            print(f"    numerals ({len(nums)}): {' '.join(nums)}")

    failures: list[str] = []
    entries = new_log_entries(diffs[LOG])
    if diffs[PLAN].changed and not entries:
        failures.append(
            "plan.md changed but log.md gained no new dated session entry "
            "(an edit to an old entry does not count)"
        )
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
