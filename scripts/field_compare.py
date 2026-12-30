# scripts/field_compare.py
"""Compare copied text with a saved copy, word for word. (s61-t4; `workflow.md`, drift-check 1.)

Drift-check 1 compares each canonical file with the place it is deployed. A
session on Claude Code cannot read the claude.ai project's fields, so there the
check could not run. With this it can: copy the field's text in the browser,
then run one of

    uv run python -m scripts.field_compare description    # the Description field
    uv run python -m scripts.field_compare instructions   # the Project instructions field
    uv run python -m scripts.field_compare PATH           # any other saved copy
    uv run python -m scripts.field_compare instructions --from FILE   # FILE, or - for stdin

Pasting into a field strips blank lines and can re-wrap the text, so the two
sides are compared as words: every run of spaces, tabs and line breaks counts as
one space. MATCH means the same words in the same order, capitals included.

Exit 0: MATCH. Exit 1: DIFFERS, and each place is printed with the words around
it, the differing words in brackets. Exit 2: CANNOT CHECK (nothing copied, no
such file, no `pbpaste`), which is not a pass. Standard library only.

Known limits, stated rather than hidden: it compares whatever is on the
clipboard, so a field copied only in part reads as a difference, and it cannot
tell a field read in a stale browser tab from the live one. `--from` leaves the
clipboard alone.
"""

from __future__ import annotations

import argparse
import difflib
import os
import subprocess
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SAVED_COPIES = {
    "description": "allostatik/deployed/claude-ai-description.md",
    "instructions": "allostatik/deployed/claude-ai-project-instructions.md",
}

CONTEXT_WORDS = 6
MAX_SHOWN = 20
WRONG_COPY_BELOW = 0.5


class UnreadableError(Exception):
    """One side could not be read, so there is no verdict to give."""


@dataclass(frozen=True)
class Difference:
    """One place where the two sides part, each shown with the words around it."""

    saved: str
    copied: str


def read_clipboard(pboard: str = "general") -> str:
    """The text on a macOS pasteboard, read as UTF-8 whatever the shell's locale says."""
    env = {k: v for k, v in os.environ.items() if k != "LC_ALL"} | {"LC_CTYPE": "UTF-8"}
    try:
        out = subprocess.run(["pbpaste", "-pboard", pboard], capture_output=True, env=env)
    except FileNotFoundError as e:
        raise UnreadableError("there is no `pbpaste` here; pass the text with --from FILE") from e
    if out.returncode != 0:
        raise UnreadableError(f"pbpaste failed: {out.stderr.decode(errors='replace').strip()}")
    return out.stdout.decode("utf-8", errors="replace")


def saved_path(name: str, root: Path = ROOT) -> Path:
    """A short name's saved copy under `root`, or `name` itself as a path."""
    if name in SAVED_COPIES:
        return root / SAVED_COPIES[name]
    return Path(name).expanduser()


def _around(words: Sequence[str], start: int, end: int) -> str:
    first, last = max(0, start - CONTEXT_WORDS), min(len(words), end + CONTEXT_WORDS)
    parts = [
        *(["..."] if first > 0 else []),
        *words[first:start],
        f"[{' '.join(words[start:end])}]",
        *words[end:last],
        *(["..."] if last < len(words) else []),
    ]
    return " ".join(parts)


def _matcher(saved: str, copied: str) -> difflib.SequenceMatcher[str]:
    return difflib.SequenceMatcher(None, saved.split(), copied.split(), autojunk=False)


def differences(saved: str, copied: str) -> list[Difference]:
    """Every place where the two texts' words part; empty when they are the same words."""
    a, b = saved.split(), copied.split()
    if a == b:
        return []
    return [
        Difference(_around(a, i1, i2), _around(b, j1, j2))
        for tag, i1, i2, j1, j2 in _matcher(saved, copied).get_opcodes()
        if tag != "equal"
    ]


def compare(name: str, copied: str, quiet: bool = False) -> int:
    """Print the verdict for `copied` against the saved copy `name` names; 0 only on a match."""
    path = saved_path(name)
    label = SAVED_COPIES.get(name, str(path))
    try:
        saved = path.read_text(encoding="utf-8")
    except OSError as e:
        raise UnreadableError(f"cannot read the saved copy {label}: {e.strerror}") from e
    if not saved.split():
        raise UnreadableError(f"the saved copy {label} is empty")
    if not copied.split():
        raise UnreadableError("the copied text is empty; copy the field's text first")

    found = differences(saved, copied)
    counts = f"saved copy {len(saved.split())} words, copied text {len(copied.split())}"
    if not found:
        print(f"MATCH  {label}: the same words in the same order ({counts})")
        return 0
    places = "1 place" if len(found) == 1 else f"{len(found)} places"
    print(f"DIFFERS  {label}: {places} ({counts})")
    if quiet:
        return 1
    if _matcher(saved, copied).ratio() < WRONG_COPY_BELOW:
        print("Under half the words are shared. Check that the right field is on the clipboard")
        print("before you read this as drift.")
    for n, d in enumerate(found[:MAX_SHOWN], start=1):
        print(f"{n}. saved:  {d.saved}")
        print(f"   copied: {d.copied}")
    if len(found) > MAX_SHOWN:
        print(f"... and {len(found) - MAX_SHOWN} more")
    return 1


def main(argv: Sequence[str] | None = None, clipboard: Callable[[], str] = read_clipboard) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument(
        "saved", help="`description`, `instructions`, or the path of any other saved copy"
    )
    ap.add_argument(
        "--from",
        dest="source",
        metavar="FILE",
        help="read the copied text from FILE (- for standard input), not the clipboard",
    )
    ap.add_argument("--quiet", action="store_true", help="print the verdict line only")
    args = ap.parse_args(argv)
    try:
        if args.source is None:
            copied = clipboard()
        elif args.source == "-":
            copied = sys.stdin.read()
        else:
            copied = Path(args.source).expanduser().read_text(encoding="utf-8")
        return compare(args.saved, copied, quiet=args.quiet)
    except UnreadableError as e:
        print(f"CANNOT CHECK: {e}")
        return 2
    except OSError as e:
        print(f"CANNOT CHECK: cannot read {args.source}: {e.strerror}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
