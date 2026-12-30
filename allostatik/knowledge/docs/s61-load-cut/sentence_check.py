"""Does every line of the old start files still stand somewhere in the new copy?

Usage: python3 -B sentence_check.py <old root> <new root> [listed.json]

The third argument is the list a build wrote of lines it cut or changed on purpose
(`places-applied-5.json`). A line of the old start that stands nowhere in the new copy
passes only if that list names it.

Reads the five files a session loads at its start from the old checkout, and
looks for each non-blank line, whole, in the new checkout's start files and
in the pages the moves made. Prints each line that stands nowhere, and the
sizes of both starts as loaded (block HTML comments stripped).
Exits 1 when a line is missing.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

START = [
    "CLAUDE.md",
    "allostatik/project-instructions.md",
    "allostatik/workflow.md",
    "allostatik/plan.md",
    "allostatik/knowledge/environment.md",
]
PAGES = [
    "allostatik/knowledge/docs/plan-items-s61.md",
    "allostatik/knowledge/render.md",
    "allostatik/knowledge/tools.md",
    "allostatik/knowledge/other-surfaces.md",
    "allostatik/knowledge/task-routine.md",
    "allostatik/knowledge/close-additions.md",
    "allostatik/knowledge/drift-surfaces.md",
    "allostatik/knowledge/panel.md",
    "allostatik/knowledge/accounts.md",
]
COMMENT = re.compile(r"<!--.*?-->", re.S)


def loaded(root: Path, names: list[str]) -> int:
    return sum(len(COMMENT.sub("", (root / n).read_text()).encode()) for n in names)


def main() -> int:
    old, new = Path(sys.argv[1]), Path(sys.argv[2])
    have: set[str] = set()
    for name in START + PAGES:
        p = new / name
        if p.exists():
            have.update(line.strip() for line in p.read_text().split("\n"))
    listed: set[str] = set()
    if len(sys.argv) > 3:
        log = json.loads(Path(sys.argv[3]).read_text())
        for c in log["cut"]:
            listed.update(c["lines"])
        listed.update(c["old"] for c in log["changed"])
    on_purpose = 0
    missing = []
    total = 0
    for name in START:
        for n, line in enumerate((old / name).read_text().split("\n"), 1):
            if not line.strip():
                continue
            total += 1
            if line.strip() not in have:  # a line may change its indent, never its words
                if line.strip() in listed:
                    on_purpose += 1
                else:
                    missing.append((name, n, line))
    for name, n, line in missing:
        print(f"MISSING {name}:{n}: {line[:160]}")
    for name in START:
        a, b = loaded(old, [name]), loaded(new, [name])
        print(f"{name}: {a} -> {b} bytes as loaded ({b - a:+d})")
    a, b = loaded(old, START), loaded(new, START)
    print(f"start, the five project files: {a} -> {b} bytes as loaded ({b - a:+d})")
    print(f"pages opened at their moment: {sum((new / n).stat().st_size for n in PAGES if (new / n).exists())} bytes on disk")
    print(f"lines checked: {total}; cut or changed on purpose and listed: {on_purpose}; missing: {len(missing)}")
    drift = kept_copies(new)
    return 1 if missing or drift else 0


def kept_copies(new: Path) -> int:
    """A second copy kept in view on purpose must match the page it copies, line for line."""
    wf = (new / "allostatik/workflow.md").read_text().split("\n")
    page = new / "allostatik/knowledge/task-routine.md"
    marker = [i for i, line in enumerate(wf) if line.startswith("Two parts of the routine stay in view here")]
    if not marker or not page.exists():
        print("kept copies: none to check")
        return 0
    source = {line.strip() for line in page.read_text().split("\n")}
    kept = []
    for line in wf[marker[0] + 1:]:
        if line.startswith("## ") or line.startswith("<!--"):
            break
        if line.strip():
            kept.append(line.strip())
    bad = [line for line in kept if line not in source]
    for line in bad:
        print(f"KEPT COPY DIFFERS from task-routine.md: {line[:140]}")
    print(f"kept copies: {len(kept)} lines of the task routine in view; differing from the page: {len(bad)}")
    return len(bad)


if __name__ == "__main__":
    sys.exit(main())
