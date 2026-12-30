# scripts/handoff_forms.py
"""Print the handoff's exact forms, once the push is through. (s61-t5; `workflow.md` Part 2.)

The handoff's file name, its title, the commit it names and the close's last
lines are exact forms (*Handoff conventions*), and the handoff waits for the
push (*Closing-protocol additions*; s40 and s41 both wrote it early). This
prints the forms, and prints them only when everything is committed and HEAD
and `origin/main` are the same commit:

    uv run python -m scripts.handoff_forms --name "load cut on the project's own text"

It reads the session number from the ledger's last `OPENED` line and the date
from the clock. With `--name` it also prints the session's `/rename` line, pushed
or not, since the name is confirmed at the close either way.

Exit 0: the forms are printed. Exit 1: NOT COMMITTED or NOT PUSHED, and no
handoff form is printed. Exit 2: CANNOT CHECK (no `OPENED` line, no
`origin/main`, no git), which is not a pass. Standard library only.

Known limits, stated rather than hidden: `origin/main` is this Mac's record of
the remote, moved by a push or a fetch from here, so a push made on another
machine is not seen until `git fetch`. With lanes on, a claim stands in for the
`OPENED` line, and this script would need to read that instead.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = "allostatik/session-ledger.md"
OUTPUTS = "Claude outputs"
REMOTE = "origin/main"
OPENED = re.compile(r"^OPENED s(\d+) ")


class UnreadableError(Exception):
    """The ledger or git could not be read, so there is no verdict to give."""


@dataclass(frozen=True)
class GitState:
    """Where HEAD stands against the remote, and what is not committed."""

    head: str
    remote: str
    ahead: int
    uncommitted: int

    @property
    def pushed(self) -> bool:
        return self.head == self.remote


def git(root: Path, *args: str) -> str:
    try:
        out = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    except FileNotFoundError as e:
        raise UnreadableError("there is no `git` here") from e
    if out.returncode != 0:
        raise UnreadableError(f"git {' '.join(args)}: {out.stderr.strip()}")
    return out.stdout.strip()


def git_state(root: Path) -> GitState:
    return GitState(
        head=git(root, "rev-parse", "--short", "HEAD"),
        remote=git(root, "rev-parse", "--short", REMOTE),
        ahead=int(git(root, "rev-list", "--count", f"{REMOTE}..HEAD")),
        uncommitted=len(git(root, "status", "--porcelain").splitlines()),
    )


def session_number(ledger: str) -> int:
    """The session that the ledger's last `OPENED` line names."""
    found = [int(m.group(1)) for line in ledger.splitlines() if (m := OPENED.match(line))]
    if not found:
        raise UnreadableError(f"{LEDGER} has no OPENED line")
    return found[-1]


def handoff_name(session: int, day: date) -> str:
    return f"traxgen-handoff-{day.isoformat()}-s{session}-to-s{session + 1}.md"


def handoff_title(session: int, day: date) -> str:
    return f"traxgen handoff — {day.isoformat()} (s{session} → s{session + 1})"


def last_lines(session: int, day: date) -> list[str]:
    """What the close's final message ends with, in order."""
    return [
        "/clear",
        f"s{session + 1} kickoff. Run the session open. "
        f"The handoff is {OUTPUTS}/{handoff_name(session, day)}.",
        "This session is closed.",
    ]


def rename_line(session: int, description: str) -> str:
    """The `/rename` line for `s<N> Traxgen <description>`; a name given whole is not doubled."""
    prefix = f"s{session} Traxgen "
    if description.lower().startswith(prefix.lower()):
        description = description[len(prefix) :]
    return f"/rename {prefix}{description.strip()}"


def report(root: Path, day: date, name: str | None) -> int:
    try:
        session = session_number((root / LEDGER).read_text(encoding="utf-8"))
    except OSError as e:
        raise UnreadableError(f"cannot read {LEDGER}: {e.strerror}") from e
    state = git_state(root)
    naming = [f"Session name:  {rename_line(session, name)}"] if name else []

    if state.uncommitted:
        files = "1 file" if state.uncommitted == 1 else f"{state.uncommitted} files"
        print(f"NOT COMMITTED  {files} changed and not committed (`git status --short`)")
        print("The handoff names a commit, so it waits for this one.", *naming, sep="\n")
        return 1
    if not state.pushed:
        commits = "1 commit" if state.ahead == 1 else f"{state.ahead} commits"
        where = f"{commits} ahead" if state.ahead else "behind it, so pull first"
        print(f"NOT PUSHED  HEAD is {state.head}, {REMOTE} is {state.remote}: {where}")
        print("The handoff waits for the push. Run this again after it.", *naming, sep="\n")
        return 1

    file = f"{OUTPUTS}/{handoff_name(session, day)}"
    written = "exists" if (root / file).is_file() else "not written yet"
    print(f"PUSHED  HEAD and {REMOTE} are both {state.head}", *naming, sep="\n")
    print(f"Handoff file:  {file}  ({written})")
    print(f"Its title:     {handoff_title(session, day)}")
    print(f"Its commit:    {state.head}")
    print("The close's last lines:", *last_lines(session, day), sep="\n")
    return 0


def main(argv: Sequence[str] | None = None, root: Path = ROOT, today: date | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--name", metavar="DESCRIPTION", help="the session's name, after `Traxgen`")
    args = ap.parse_args(argv)
    try:
        return report(root, today or date.today(), args.name)
    except UnreadableError as e:
        print(f"CANNOT CHECK: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
