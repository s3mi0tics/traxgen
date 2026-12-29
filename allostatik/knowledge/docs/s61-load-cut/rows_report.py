"""Write rows.md: what each row of the load cut moves, by name, and every new word in view.

Usage: python3 -B rows_report.py <old root> <new root> > rows.md

Two lists, both built from the two checkouts and nothing else:
  1. Every line that is in the new copy's start files and was not in the old
     ones. These are the only new words a session will have in view.
  2. For each page, the moment it is opened and every item that moved to it,
     named by its opening words, with its size.
"""
from __future__ import annotations

import sys
from pathlib import Path

START = ["CLAUDE.md", "allostatik/project-instructions.md", "allostatik/workflow.md",
         "allostatik/plan.md", "allostatik/knowledge/environment.md"]
PAGES = [
    ("A, B", "allostatik/knowledge/docs/plan-items-s61.md"),
    ("C", "allostatik/knowledge/tools.md"),
    ("D", "allostatik/knowledge/other-surfaces.md"),
    ("E, I", "allostatik/knowledge/render.md"),
    ("F", "allostatik/knowledge/task-routine.md"),
    ("G", "allostatik/knowledge/close-additions.md"),
    ("H", "allostatik/knowledge/drift-surfaces.md"),
    ("I", "allostatik/knowledge/panel.md"),
]


def name_of(line: str) -> str:
    text = line.strip()
    return text if len(text) <= 110 else text[:110].rsplit(" ", 1)[0] + " ..."


def main() -> None:
    old, new = Path(sys.argv[1]), Path(sys.argv[2])
    print("# s61 load cut: what moves, row by row\n")
    print("Built by `rows_report.py` from the old copy (main at `9b76433`) and the new copy (branch `s61-trial-clean`). "
          "Nothing here has landed on main.\n")
    print("## 1. Every new line in view\n")
    print("These lines are in the new copy's start files and not in the old ones. Every other line in view is an old line, "
          "unchanged.\n")
    old_all = {line.strip() for name in START for line in (old / name).read_text().split("\n")}
    for name in START:
        fresh = [line for line in (new / name).read_text().split("\n") if line.strip() and line.strip() not in old_all]
        if not fresh:
            continue
        print(f"### `{name}`\n")
        for line in fresh:
            print(f"> {line.strip()}\n")
    print("## 2. What moved, by page\n")
    for rows, name in PAGES:
        p = new / name
        if not p.exists():
            continue
        lines = p.read_text().split("\n")
        when = next((line for line in lines if line.startswith("**Read this")), "")
        print(f"### Row {rows}: `{name}` ({p.stat().st_size:,} bytes)\n")
        print(f"{when}\n")
        body_start = next(i for i, line in enumerate(lines) if line.startswith("## ") or line[:1].isdigit())
        items: list[tuple[str, int]] = []
        for line in lines[body_start:]:
            if not line.strip():
                continue
            if line.startswith("## "):
                items.append((f"**{line[3:]}**", -1))
            elif line[0] in " \t" and items and items[-1][1] >= 0:
                items[-1] = (items[-1][0], items[-1][1] + len(line.encode()) + 1)
            else:
                items.append((name_of(line), len(line.encode()) + 1))
        for text, n in items:
            print(f"\n{text}\n" if n < 0 else f"- ({n:,} B) {text}")
        print()


if __name__ == "__main__":
    main()
