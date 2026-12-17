# scripts/convert_record.py
"""Split the old record into one file per entry, as Allostatik v0.5.0's CONVERTING.md asks (s59-t7).

Reads decisions.md, observations.md and log.md from COMMIT (never the working tree), writes the
entry files, the non-entry pieces, the lists, the change files and record-conversion/README.md,
and prints what it wrote. Idempotent: a rerun on the same commit writes the same bytes. The proof
is not this script but the project's own `sh allostatik/scripts/check-entries.sh converted COMMIT`.

Where this project's record differs from what the page covers, it does what the s59-t7 report
proposes, and each such place is a call for Colby:
  - log.md is date-named, not `Session N`: an entry starts at a top-level `- **<date>` bullet or a
    `#### s<N>` heading; it is `s<N>-outcomes` from the first `s<N>` in its label, and an entry
    with none is `<date>-outcomes`. `## Retired ...` and `#### The plan's last word` are retired
    blocks, `s<N>-retired`.
  - `*Re-fired s<N>:*` paragraphs in observations.md are firing records, not part of the
    observation above them: each is its own non-entry piece, copied verbatim to changes/notes/.

Usage: uv run python -m scripts.convert_record --root DIR --commit SHA [--readmes TEMPLATE_DIR]
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

A = "allostatik"
THIS_SESSION = "s59"
NUMBERED = re.compile(rb"^(\d+)\. ")
REFIRED = re.compile(rb"^\*Re-fired (s\d+)")
LOG_DATED = re.compile(rb"^- \*\*(\d{4}-\d{2}-\d{2})")
LOG_SESSION_HEADING = re.compile(rb"^#### s(\d+)\s*$")
LOG_RETIRED = re.compile(rb"^(## Retired |#### The plan's last word)")
SESSION_TOKEN = re.compile(r"\bs(\d+)\b")


@dataclass
class Piece:
    """One piece of an old file: an entry file or a run of non-entry lines."""

    start: int  # 1-based line in the old file
    path: str  # from the project root
    data: bytes
    entry: bool


@dataclass
class Split:
    """An old file's pieces, in order; joined they are the old file."""

    name: str
    pieces: list[Piece] = field(default_factory=list)
    other_count: int = 0
    run: list[bytes] = field(default_factory=list)
    run_start: int = 0

    def other(self, line_no: int, line: bytes) -> None:
        if not self.run:
            self.run_start = line_no
        self.run.append(line)

    def flush(self) -> None:
        if not self.run:
            return
        data = b"".join(self.run)
        if data == b"\n":
            path = f"{A}/record-conversion/blank.md"
        else:
            self.other_count += 1
            first = next((ln for ln in self.run if ln.strip()), b"")
            label = (
                "header" if self.other_count == 1 else (slug(first.decode()) if first else "blank")
            )
            path = f"{A}/record-conversion/{self.name}/{self.other_count:04d}-{label}.md"
        self.pieces.append(Piece(self.run_start, path, data, entry=False))
        self.run = []

    def entry(self, line_no: int, path: str, lines: list[bytes]) -> None:
        self.flush()
        self.pieces.append(Piece(line_no, path, b"".join(lines), entry=True))


def git(root: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(root), "--no-optional-locks", *args], check=True, capture_output=True
    ).stdout


def lines_of(data: bytes) -> list[bytes]:
    """Lines with their newline kept, so they join back to the exact bytes."""
    parts = data.split(b"\n")
    lines = [p + b"\n" for p in parts[:-1]]
    if parts[-1]:
        lines.append(parts[-1])
    return lines


def comment_mask(lines: list[bytes]) -> list[bool]:
    """True for each line that opens, closes or sits inside an HTML comment."""
    mask, inside = [], False
    for line in lines:
        touched, rest = inside, line
        while True:
            if inside:
                j = rest.find(b"-->")
                if j < 0:
                    break
                inside, rest = False, rest[j + 3 :]
            else:
                i = rest.find(b"<!--")
                if i < 0:
                    break
                touched, inside, rest = True, True, rest[i + 4 :]
        mask.append(touched)
    return mask


def slug(claim: str) -> str:
    """The first four words of a claim, lower case, letters and digits only, joined by hyphens."""
    words = [re.sub(r"[^a-z0-9]", "", w.lower()) for w in claim.split()]
    return "-".join([w for w in words if w][:4]) or "entry"


def split_decisions(lines: list[bytes]) -> Split:
    mask = comment_mask(lines)
    seps = [i for i, ln in enumerate(lines) if not mask[i] and re.match(rb"^\|\s*:?-{3}", ln)]
    if len(seps) != 1:
        sys.exit(f"decisions.md holds {len(seps)} tables; CONVERTING.md step 1 says stop")
    s = Split("decisions")
    row = 0
    in_rows = False
    for i, line in enumerate(lines):
        if i == seps[0] + 1:
            in_rows = True
        if in_rows and not line.startswith(b"|"):
            in_rows = False
        if in_rows and not mask[i]:
            row += 1
            claim = line.decode().lstrip("|").split(" | ")[0]
            s.entry(i + 1, f"{A}/decisions/d{row:03d}-{slug(claim)}.md", [line])
        else:
            s.other(i + 1, line)
    s.flush()
    return s


def split_observations(lines: list[bytes]) -> tuple[Split, list[tuple[str, bytes]]]:
    """Pieces, and the re-fired records as (sitting, text) for changes/notes/."""
    mask = comment_mask(lines)

    def boundary(j: int) -> bool:
        ln = lines[j]
        return mask[j] or bool(NUMBERED.match(ln)) or ln.startswith(b"#") or bool(REFIRED.match(ln))

    s = Split("observations")
    refired: list[tuple[str, bytes]] = []
    seen: set[int] = set()
    i, n = 0, len(lines)
    while i < n:
        m = None if mask[i] else NUMBERED.match(lines[i])
        if not m:
            r = REFIRED.match(lines[i])
            if r and not mask[i]:
                refired.append((r.group(1).decode(), lines[i]))
            s.other(i + 1, lines[i])
            i += 1
            continue
        num = int(m.group(1))
        if num in seen:
            sys.exit(
                f"observation #{num} appears twice; CONVERTING.md step 1 renumbers the later one"
            )
        seen.add(num)
        j = i + 1
        while j < n and not boundary(j):
            j += 1
        k = j
        while k > i + 1 and not lines[k - 1].strip():
            k -= 1
        claim = lines[i][m.end() :].decode()
        s.entry(i + 1, f"{A}/observations/{num:03d}-{slug(claim)}.md", lines[i:k])
        for t in range(k, j):
            s.other(t + 1, lines[t])
        i = j
    s.flush()
    return s, refired


def split_log(lines: list[bytes]) -> Split:
    mask = comment_mask(lines)
    starts: list[tuple[int, str]] = []
    used: dict[str, int] = {}
    for i, ln in enumerate(lines):
        if mask[i]:
            continue
        text = ln.decode()
        if LOG_RETIRED.match(ln):
            m = SESSION_TOKEN.search(text)
            base = f"s{m.group(1)}-retired" if m else "retired"
        elif LOG_SESSION_HEADING.match(ln):
            base = f"s{LOG_SESSION_HEADING.match(ln).group(1).decode()}-outcomes"
        elif d := LOG_DATED.match(ln):
            label = text[3:].split(":**", 1)[0]
            m = SESSION_TOKEN.search(label)
            base = f"s{m.group(1)}-outcomes" if m else f"{d.group(1).decode()}-outcomes"
        else:
            continue
        used[base] = used.get(base, 0) + 1
        name = base if used[base] == 1 else f"{base}-{used[base]}"
        starts.append((i, f"{A}/log/{name}.md"))
    s = Split("log")
    first = starts[0][0] if starts else len(lines)
    for i in range(first):
        s.other(i + 1, lines[i])
    for idx, (i, path) in enumerate(starts):
        end = starts[idx + 1][0] if idx + 1 < len(starts) else len(lines)
        s.entry(i + 1, path, lines[i:end])
    s.flush()
    return s


@dataclass
class Seen:
    """The first commit showing each observation's number, and the first showing it promoted."""

    first: dict[int, tuple[str, str]] = field(default_factory=dict)  # num -> (date, subject)
    promoted: dict[int, tuple[str, str]] = field(default_factory=dict)


def observation_history(root: Path) -> Seen:
    raw = git(
        root,
        "log",
        "--follow",
        "--date=short",
        "--format=@@%H%x09%ad%x09%s",
        "--name-only",
        "--",
        f"{A}/observations.md",
    ).decode()
    commits: list[tuple[str, str, str, str]] = []
    for block in raw.split("@@")[1:]:
        head, *rest = block.split("\n")
        sha, date, subject = head.split("\t", 2)
        path = next(p for p in rest if p.strip())
        commits.append((sha, date, subject, path))
    seen = Seen()
    for sha, date, subject, path in reversed(commits):
        lines = lines_of(git(root, "show", f"{sha}:{path}"))
        mask = comment_mask(lines)
        section = ""
        for i, ln in enumerate(lines):
            if mask[i]:
                continue
            if ln.startswith(b"## "):
                section = ln[3:].strip().decode()
            elif m := NUMBERED.match(ln):
                num = int(m.group(1))
                seen.first.setdefault(num, (date, subject))
                if section.startswith("Promoted"):
                    seen.promoted.setdefault(num, (date, subject))
    return seen


def sitting_of(subject: str) -> str | None:
    """The session a commit subject names, only when it names exactly one."""
    named = {m.group(1) for m in SESSION_TOKEN.finditer(subject)}
    return f"s{named.pop()}" if len(named) == 1 else None


def change_files(obs: Split, lines: list[bytes], seen: Seen) -> dict[str, bytes]:
    out: dict[str, bytes] = {}
    promoted_now: set[int] = set()
    section = ""
    for ln in lines:
        if ln.startswith(b"## "):
            section = ln[3:].strip().decode()
        elif (m := NUMBERED.match(ln)) and section.startswith("Promoted"):
            promoted_now.add(int(m.group(1)))
    for p in obs.pieces:
        if not p.entry:
            continue
        stem = Path(p.path).stem
        num = int(stem[:3])
        date, subject = seen.first[num]
        body = f"entry: {stem}\nwhat: first-seen\ndate: {date}\n"
        if (who := sitting_of(subject)) is not None:
            body += f"sitting: {who}\n"
        out[f"{A}/changes/{THIS_SESSION}-{num:03d}-first-seen.md"] = body.encode()
        if num in promoted_now:
            pdate, _ = seen.promoted[num]
            out[f"{A}/changes/{THIS_SESSION}-{num:03d}-promoted.md"] = (
                f"entry: {stem}\nwhat: promoted\ndate: {pdate}\nsitting: {THIS_SESSION}\n".encode()
            )
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--commit", required=True)
    ap.add_argument(
        "--readmes", type=Path, help="templates/project-boilerplate/allostatik at the tag"
    )
    args = ap.parse_args()
    root: Path = args.root
    commit = git(root, "rev-parse", "--short", f"{args.commit}^{{commit}}").decode().strip()

    old = {
        name: lines_of(git(root, "show", f"{commit}:./{A}/{name}.md"))
        for name in ("decisions", "observations", "log")
    }
    dec = split_decisions(old["decisions"])
    obs, refired = split_observations(old["observations"])
    log = split_log(old["log"])

    files: dict[str, bytes] = {}
    for sp in (dec, obs, log):
        joined = b"".join(p.data for p in sp.pieces)
        if joined != b"".join(old[sp.name]):
            sys.exit(f"{sp.name}: pieces do not rejoin to the old file; nothing written")
        for p in sp.pieces:
            if p.path in files and files[p.path] != p.data:
                sys.exit(f"{p.path} would hold two different pieces; nothing written")
            files[p.path] = p.data
        files[f"{A}/record-conversion/{sp.name}.list"] = "".join(
            f"{p.start} {p.path}\n" for p in sp.pieces
        ).encode()

    note_used: dict[str, int] = {}
    for who, text in refired:
        note_used[who] = note_used.get(who, 0) + 1
        suffix = "" if note_used[who] == 1 else f"-{note_used[who]}"
        files[f"{A}/changes/notes/{who}-refired{suffix}.md"] = text
    files.update(change_files(obs, old["observations"], observation_history(root)))
    files[f"{A}/record-conversion/README.md"] = (
        "Each `.list` here maps the old decisions.md, observations.md or log.md to its pieces:"
        " one line per piece, its old start line and its path, in order.\n"
        f"The old files are at commit {commit}, the last that holds them;"
        f" `sh allostatik/scripts/check-entries.sh converted {commit}` rebuilds them.\n"
    ).encode()
    if args.readmes:
        for folder in ("decisions", "observations", "changes", "log"):
            files[f"{A}/{folder}/README.md"] = (args.readmes / folder / "README.md").read_bytes()

    for rel, data in files.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    written = set(files)
    stray = sorted(
        str(p.relative_to(root))
        for d in ("decisions", "observations", "changes", "log", "record-conversion")
        for p in (root / A / d).rglob("*")
        if p.is_file() and str(p.relative_to(root)) not in written
    )
    for sp in (dec, obs, log):
        entries = sum(p.entry for p in sp.pieces)
        others = len(sp.pieces) - entries
        print(f"{sp.name}.md: {len(old[sp.name])} lines, {entries} entries, {others} other pieces")
    changes = [f for f in files if re.fullmatch(rf"{A}/changes/s\d+-\d+-[a-z-]+\.md", f)]
    print(f"change files: {len(changes)}; notes: {len(refired)}; commit read: {commit}")
    print(f"stray files not written by this run: {len(stray)}")
    for f in stray:
        print(f"  {f}")


if __name__ == "__main__":
    main()
