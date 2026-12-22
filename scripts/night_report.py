# scripts/night_report.py
"""The morning summary of a night (s58-t25): one screen, from the night's own records.

    uv run python -m scripts.night_report screenshots/night/<stamp>
    uv run python -m scripts.night_report screenshots/night/<stamp> \\
        --also screenshots/deliver/<stamp>
    uv run python -m scripts.night_report <night folder> --no-coverage   # skip the 35 s search

Reads `night.json` and each round's `deliver.json` (a round's recorded folder is tried
first, relative to the night folder since s59-t19; if it is gone, as an s58 night's
absolute path into a removed worktree is, the deliver folder of the same name beside
the night folder).
`--also` adds deliver folders run outside the runner. Prints rounds and how each
ended (a dead boot with its cause, a planted check that did not load with its code and
screen, s59-t33) and the power reading before its boot (s59-t50), the codes
(verified first, one per line, each once however many rounds list it; a code in one
of Colby's buckets followed by `goal hidden` or `switch one marble`, s59, read from
night.json when its round's folder is gone; a stored label `label_corrections` corrects
is reported corrected and says so, s59-t54), under the codes count a `REPEAT:` line
for each code two or more of the night's rounds handed out (s59-t28; `--also` folders
are not rounds) and one for each build handed out under two or more codes (s59-t75,
`same_build`; `--also` folders count here), coverage of the placements the search can
make, uploads, boots, each
swap wait after three dead boots (s59), the stop reason, and the night's tokens
(`night_tokens`, from the window's transcripts).

Read-only: it never boots, uploads or writes.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import sys
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from scripts import night_coverage, night_tokens
from scripts.label_corrections import Correction, reported_label, reported_marks
from scripts.night import BOOTED, Outcome, count_uploads, gb, power_words, resolve_path
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory

VERIFIED = night_coverage.VERIFIED
UNVERIFIED = night_coverage.UNVERIFIED
MARKS = night_coverage.MARKS
GOAL_HIDDEN = night_coverage.GOAL_HIDDEN
SWITCH_ONE_MARBLE = night_coverage.SWITCH_ONE_MARBLE

# Same depth `night_coverage` defaults to, so "wanted" means what its table means.
MAX_MIDDLE = 2
MAX_RAILS = 1


@dataclass
class Folder:
    """One deliver folder as the report reads it."""

    path: Path
    manifest: dict | None
    uploads: int
    booted: bool
    dead: bool = False


@dataclass
class Report:
    codes: dict[str, str] = field(default_factory=dict)  # code -> label, first seen wins
    marks: dict[str, frozenset[str]] = field(default_factory=dict)  # code -> its buckets
    corrected: dict[str, Correction] = field(default_factory=dict)  # s59-t54
    courses: list[night_coverage.HandedOut] = field(default_factory=list)
    lines: list[str] = field(default_factory=list)
    uploads: int = 0
    boots: int = 0
    dead_boots: int = 0
    checks_not_loaded: int = 0  # s59-t33


def _json(path: Path) -> object:
    return json.loads(path.read_text()) if path.is_file() else None


def resolve_folder(recorded: str, night_folder: Path) -> Path:
    """The round's deliver folder: where night.json says, else the same-named folder
    under screenshots/deliver beside screenshots/night (a worktree's copy is gone)."""
    path = resolve_path(night_folder, recorded)
    if path.is_dir():
        return path
    return night_folder.resolve().parent.parent / "deliver" / path.name


def read_folder(path: Path) -> Folder:
    manifest = _json(path / "deliver.json")
    manifest = manifest if isinstance(manifest, dict) else None
    return Folder(path, manifest, count_uploads(path), booted=manifest is not None)


def add_code(report: Report, code: str, stored: str, marks: frozenset[str]) -> None:
    """One code's label and marks, with its correction applied (s59-t54)."""
    label, fix = reported_label(code, stored)
    report.codes[code] = label
    report.marks[code] = reported_marks(marks, fix)
    if fix:
        report.corrected[code] = fix


def code_line(report: Report, code: str, label: str) -> str:
    """`CODE  label, marks`, and what a corrected label was stored as and on whose word."""
    fix = report.corrected.get(code)
    note = f" (corrected from {fix.stored}: {fix.decided_by})" if fix else ""
    return f"{code}  {label}{night_coverage.mark_words(report.marks[code])}{note}"


def add_codes(report: Report, manifest: dict, stamp: str) -> None:
    """The handed-out codes of the deliver folder named `stamp`, each once; a code's
    label and marks are its first sighting's."""
    unverified = set(manifest.get("unverified", []))
    marked = night_coverage.mark_lists(manifest)
    rows = {r.get("code"): r for r in manifest.get("rows", [])}
    for code in manifest.get("delivered", []):
        if code in report.codes:
            continue
        add_code(report, code, UNVERIFIED if code in unverified else VERIFIED,
                 frozenset(m for m, codes in marked.items() if code in codes))
        if code in rows:
            # A row whose route cannot be read still counts as a code.
            with contextlib.suppress(KeyError, ValueError, TypeError):
                report.courses.append(night_coverage.HandedOut(
                    code, stamp, manifest.get("palette"), night_coverage.route_of(rows[code]),
                    report.codes[code], report.marks[code]))


def same_build(
    courses: Iterable[night_coverage.HandedOut],
) -> list[list[night_coverage.HandedOut]]:
    """The handed-out courses that are one build under two or more codes (s59-t75), in
    the order the report reads them: the rounds, then the `--also` folders.

    deliver titles a course by its index in the round, so one route picked at two
    indexes is two files and two share codes, which the code's own `REPEAT:` line cannot
    see. A build here is what a deliver.json row holds of the course: its tiles (kind,
    cell, turn) and its rails (the piece each leaves, direction, drop), as
    `night_coverage.route_of` reads them, compared exactly: one cell, turn or rail apart
    is another build. A row does not hold where a level stands, and a rail-fed level can
    stand at more than one centre under the same tiles and rails, so two such courses
    read as one build. A code whose row cannot be read has no build and is never flagged.
    """
    by_build: dict[tuple[object, object], list[night_coverage.HandedOut]] = {}
    for course in courses:
        by_build.setdefault((course.route.tiles, course.route.rails), []).append(course)
    return [twins for twins in by_build.values() if len(twins) > 1]


def same_build_line(
    twins: list[night_coverage.HandedOut], rounds_of: Mapping[str, set[int]],
) -> str:
    """`REPEAT: the same tiles and rails under N codes: CODE (round 1), CODE (round 3)`.
    A code from an `--also` folder has no round and says `also <folder>`."""
    def where(course: night_coverage.HandedOut) -> str:
        rounds = sorted(rounds_of.get(course.code, ()))
        if not rounds:
            return f"also {course.stamp}"
        return ("rounds " if len(rounds) > 1 else "round ") + ", ".join(map(str, rounds))
    return (f"REPEAT: the same tiles and rails under {len(twins)} codes: "
            + ", ".join(f"{c.code} ({where(c)})" for c in twins))


def why(r: dict) -> str:
    """Why a round did not play (s59-t33): a dead boot's cause, or the codes, causes
    and screens of the planted checks that did not load. Empty for any other round,
    and for a round from before s59-t33."""
    if r["outcome"] == Outcome.CHECK_NOT_LOADED.value:
        return f" ({r['detail']})"
    return f" ({r['cause']})" if r.get("cause") else ""


def power(r: dict) -> str:
    """The power reading before the round's boot (s59-t50); empty for an older round."""
    source = r.get("power_source")
    return "" if source is None else f"; power {power_words(source, r.get('battery_pct'))}"


def probe_line(r: dict) -> str:
    """A probe round hands out nothing: say what it played, its judge, and whether it died."""
    plays = r.get("plays", len(r["probe"]) * r.get("runs", 1))
    if r.get("judge"):
        exit_code = r.get("judge_exit")
        judge = f"judge {r['judge']} " + ("not run" if exit_code is None else f"exit {exit_code}")
    else:
        judge = "no judge"
    life = "DEAD" if r["outcome"] == Outcome.DEAD_BOOT.value else r["outcome"]
    return (f"  round {r['index']} {r['name']}: probe, {life}{why(r)}, {len(r['probe'])} codes, "
            f"{r.get('loaded', 0)} of {plays} plays loaded; {judge}; "
            f"{r.get('uploads', 0)} uploads, {r['seconds'] / 60:.0f} min{power(r)}")


def round_line(r: dict) -> str:
    if "probe" in r:
        return probe_line(r)
    handed = r.get("handed_out", [])
    labels = [reported_label(h["code"], h.get("label", "")) for h in handed]
    verified = sum(1 for label, _ in labels if label == VERIFIED)
    fixed = sum(1 for _, fix in labels if fix)
    corrected = f", {fixed} corrected" if fixed else ""
    met = {True: "met", False: "MISSED", None: "not judged"}[r.get("met")]
    return (f"  round {r['index']} {r['name']}: {r['outcome']}{why(r)}, {len(handed)} handed "
            f"out ({verified} verified{corrected}), declared {r['min_handed_out']}: {met}; "
            f"{r['uploads']} uploads, {r['seconds'] / 60:.0f} min{power(r)}")


def swap_wait_line(wait: dict) -> str:
    """One swap wait (s59): its dead boots, swap at its first and last check, its end."""
    match [c["swap_mb"] for c in wait["checks"]]:
        case []:
            span = "no check"
        case [only]:
            span = f"1 check, swap {gb(only)}"
        case [first, *between, last]:
            span = f"{len(between) + 2} checks, swap {gb(first)} to {gb(last)}"
    rounds = ", ".join(str(i) for i in wait["dead_rounds"])
    return (f"swap wait after dead boots in rounds {rounds}: {span}; "
            f"{wait['result'] or 'not ended'}")


def tokens_line(night: dict, night_folder: Path, project_dir: Path | None) -> str:
    """Tokens for the night's window, or why they are not measured."""
    try:
        since = datetime.fromisoformat(night["started"]).astimezone()
        end = (night.get("stopped") or {}).get("at") or night["until"]
        until = datetime.fromisoformat(end).astimezone()
    except (KeyError, ValueError):
        return "tokens: not measured (no usable window in night.json)"
    folder = project_dir or night_tokens.default_project_dir(night_folder.resolve().parents[2])
    if not folder.is_dir():
        return f"tokens: not measured (no transcripts at {folder})"
    meter = night_tokens.measure(folder, since, until)
    if not meter.messages:
        return "tokens: not measured (no messages in the window)"
    return "tokens, " + f"{since:%H:%M} to {until:%H:%M}:\n" + "\n".join(
        "  " + ln for ln in night_tokens.format_report(meter).splitlines())


def coverage_line(courses: list[night_coverage.HandedOut],
                  wanted: Callable[[], set[night_coverage.Placement]] | None) -> str:
    seen: set[night_coverage.Placement] = set()
    for c in courses:
        seen |= night_coverage.placements(c.route)
    if wanted is None:
        return f"coverage: {len(seen)} placements held (wanted not searched)"
    want = wanted()
    gone = want - seen
    verdict = "MET" if not gone else f"{len(gone)} of {len(want)} placements missing"
    return f"coverage: {verdict} ({len(want & seen)} of {len(want)} wanted held)"


def build(night_folder: Path, also: list[Path], *, wanted: Callable[[], set] | None,
          project_dir: Path | None = None) -> list[str]:
    night = json.loads((night_folder / "night.json").read_text())
    rep = Report()
    out = [f"night {night_folder.name}: {night['started']} to "
           f"{(night.get('stopped') or {}).get('at', 'not stopped')}"]
    out.append("rounds:")
    folders: list[Folder] = []
    # code -> the rounds that handed it out; a round naming a code twice counts once.
    rounds_of: dict[str, set[int]] = {}
    for r in night["rounds"]:
        out.append(round_line(r))
        if "probe" not in r:  # a probe round has no deliver folder and no codes
            folder = read_folder(resolve_folder(r["folder"], night_folder))
            folders.append(folder)
            handed = [h["code"] for h in r.get("handed_out", [])]
            for code in handed + (folder.manifest or {}).get("delivered", []):
                rounds_of.setdefault(code, set()).add(r["index"])
        if r["outcome"] in {o.value for o in BOOTED}:
            rep.boots += 1
            rep.dead_boots += r["outcome"] == Outcome.DEAD_BOOT.value
            rep.checks_not_loaded += r["outcome"] == Outcome.CHECK_NOT_LOADED.value
    # Uploads, from the runner's own count (rounds' uploads); folders only for --also.
    rep.uploads = sum(r["uploads"] for r in night["rounds"])
    for path in also:
        folder = read_folder(path)
        folders.append(folder)
        n = len(folder.manifest["delivered"]) if folder.manifest else 0
        out.append(f"  also {path.name}: {n} handed out, {folder.uploads} uploads")
        rep.uploads += folder.uploads
        rep.boots += folder.booted
    for folder in folders:
        if folder.manifest is not None:
            add_codes(rep, folder.manifest, folder.path.name)
    # A round's folder that is gone still has its codes, and since s59 their marks, in
    # night.json.
    for h in night.get("handed_out", []):
        if h["code"] not in rep.codes:
            add_code(rep, h["code"], h["label"], night_coverage.marks_of(h))

    ordered = sorted(rep.codes.items(), key=lambda kv: kv[1] != VERIFIED)
    n_ver = sum(1 for _, lab in ordered if lab == VERIFIED)
    hidden = sum(GOAL_HIDDEN in m for m in rep.marks.values())
    switch = sum(SWITCH_ONE_MARBLE in m for m in rep.marks.values())
    out.append(f"codes: {len(ordered)} ({n_ver} verified, {len(ordered) - n_ver} unverified valid"
               + (f", {hidden} of them {MARKS[GOAL_HIDDEN]}" if hidden else "")
               + (f"; {switch} {MARKS[SWITCH_ONE_MARBLE]}" if switch else "")
               + (f"; {len(rep.corrected)} corrected" if rep.corrected else "") + ")")
    out += [f"REPEAT: {code} handed out in rounds {', '.join(map(str, sorted(rounds)))}"
            for code, rounds in rounds_of.items() if len(rounds) > 1]
    out += [same_build_line(twins, rounds_of) for twins in same_build(rep.courses)]
    out += [code_line(rep, code, lab) for code, lab in ordered]
    out.append(coverage_line(rep.courses, wanted))
    out.append(f"uploads: {rep.uploads} (cap {night.get('upload_cap', '?')})")
    unloaded = (f", {rep.checks_not_loaded} with a planted check not loaded"
                if rep.checks_not_loaded else "")
    out.append(f"boots: {rep.boots} ({rep.dead_boots} dead{unloaded})")
    out += [swap_wait_line(w) for w in night.get("swap_waits", [])]
    stopped = night.get("stopped")
    out.append("stopped: " + (f"{stopped['reason']}: {stopped['detail']}" if stopped
                              else "not recorded (the night may still be running)"))
    out.append(tokens_line(night, night_folder, project_dir))
    return out


def main(argv: list[str] | None = None, *, inventory: Inventory = PRO_VERTICAL_STARTER_SET,
         project_dir: Path | None = None, out: Callable[[str], None] = print) -> int:
    parser = argparse.ArgumentParser(prog="night_report", description=__doc__.splitlines()[0])
    parser.add_argument("night", type=Path, help="a screenshots/night/<stamp> folder")
    parser.add_argument("--also", type=Path, nargs="*", default=[],
                        help="deliver folders run outside the runner")
    parser.add_argument("--no-coverage", action="store_true",
                        help="skip the search for wanted placements (about 35 s)")
    args = parser.parse_args(argv)
    if not (args.night / "night.json").is_file():
        print(f"no night.json in {args.night}", file=sys.stderr)
        return 2
    wanted = None if args.no_coverage else (
        lambda: night_coverage.reachable(inventory, max_middle=MAX_MIDDLE, max_rails=MAX_RAILS))
    for line in build(args.night, args.also, wanted=wanted, project_dir=project_dir):
        out(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
