# Path: traxgen/scripts/night_coverage.py
"""Has a limits night covered the palette? The coverage finish line of D132 (s57-t3).

    uv run python -m scripts.night_coverage                       # every deliver run on disk
    uv run python -m scripts.night_coverage --since 20261201-050000
    uv run python -m scripts.night_coverage --palettes 10         # also want 10 random palettes

A *placement* is one fact about one piece kind in a handed-out course:

- ``rotation r``: the piece stood at hex rotation r;
- ``rail end`` / ``no rail``: a rail left or landed on it, or none did;
- ``raised`` / ``ground``: it stood above the ground (stackers or a level), or on it.

The three axes are counted apart, not as a cross product: the unattended-loop proposal's
decision 4 asks for every rotation, with and without rails and height.

What counts as *wanted* comes from `route_search`, never a hand list: every
placement some VALID route can hold, searched with rails and levels on the
standard square, up to `--max-pieces` middle pieces and `--max-rails` rails. Each
placement needs one route the checker and validator call VALID as its witness, so a
placement the search cannot make is never wanted, and the line can be met.

Only courses a deliver run handed out count: the codes in its deliver.json's
top-level ``delivered`` list (a row marked delivered beyond ``--count``, or in a
boot whose grader failed, was played and not handed out). Since s57-t21 a handed-out
course is *verified* (its trail seen to end in the goal, and since s59-t53 the rules
call it VALID) or *unverified valid* (the rules pass, the button is active, the
reader cannot tell): coverage counts both, and the placements only unverified
courses hold are listed on their own line. An
unverified course whose goal the camera cannot see (the row's ``goal_hidden``, s59)
is listed with ``goal hidden``: the bucket the rules verify later. One the checker
let in past its narrowed switch guard (``switch_one_marble``, s59-t5) is listed with
``switch one marble``, and the first line counts both buckets (`MARKS`). A row
with no ``label`` was written before s57-t21, when only verified courses were
handed out, and reads as verified. A stored label that a later reading corrected is
read through `label_corrections.reported_label` (s59-t61): the course counts under
the corrected label and bucket, and its line says ``corrected from`` the stored one.
deliver.json itself is never rewritten. Three layouts are read:
rows with ``rails`` (from, direction, drop), rows with the older single
launch-pad ``rail`` (direction, drop, length), and rows with neither.

Prints a table per piece (`+` covered, `~` covered by unverified-valid courses only,
`-` missing) and the verdict ``coverage: MET`` (exit 0) or
``coverage: N of M placements missing`` (exit 1). With ``--palettes K``, a second
line says whether K palettes other than the whole set each produced a handed-out
code, and a shortfall also exits 1.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from scripts.label_corrections import GOAL_HIDDEN, Correction, reported_label, reported_marks
from traxgen.__main__ import SETS
from traxgen.boards import STANDARD_SQUARE
from traxgen.hex import HexVector
from traxgen.inventory import Inventory
from traxgen.route_search import LEVEL_DROPS, Route, _candidates, _is_valid, _plates
from traxgen.trail import FinishLabel
from traxgen.types import TileKind

DELIVER_ROOT = Path("screenshots/deliver")
# deliver.json's row labels (`trail.FinishLabel`'s values, s57-t21); a row without one
# predates them and was handed out only because its trail was seen to finish.
VERIFIED = FinishLabel.VERIFIED.value
UNVERIFIED = FinishLabel.UNVERIFIED_VALID.value

# Colby's buckets (s59 calls 3, 5 and 8), each a key on deliver.json's rows and on
# night.json's handed-out entries, and a top-level deliver.json list of the handed-out
# codes that carry it. `goal_hidden`: unverified valid because the camera cannot see the
# goal (s59-t3). `switch_one_marble`: the checker's mark on a course its narrowed switch
# guard let back in (`TrackVerdict.switch_one_marble`, s59-t5). A file written before a
# mark existed lacks its key, which reads as unmarked. The value is what a report prints.
# `GOAL_HIDDEN`'s key is defined in `label_corrections` (s59-t75), whose `reported_marks`
# adds it to a corrected code; it is imported above and read from here as before.
SWITCH_ONE_MARBLE = "switch_one_marble"
MARKS = {GOAL_HIDDEN: "goal hidden", SWITCH_ONE_MARBLE: "switch one marble"}

# A placement: (kind, axis, value), axis one of "rotation", "rail", "raised".
Placement = tuple[TileKind, str, int | bool]


def marks_of(record: Mapping[str, object]) -> frozenset[str]:
    """The marks a deliver.json row or a night.json handed-out entry carries."""
    return frozenset(m for m in MARKS if record.get(m))


def mark_lists(manifest: Mapping[str, Any]) -> dict[str, set[str]]:
    """deliver.json's top-level mark lists as sets of codes; a list the file predates is
    left out, so a reader can tell "not marked" from "not recorded"."""
    return {m: set(manifest[m]) for m in MARKS if m in manifest}


def mark_words(marks: Iterable[str]) -> str:
    """`, goal hidden, switch one marble`: a code's marks as a report prints them after
    its label, in `MARKS`' order; empty for an unmarked code."""
    held = set(marks)
    return "".join(f", {words}" for m, words in MARKS.items() if m in held)


@dataclass(frozen=True)
class HandedOut:
    """One handed-out course: its code, the run it came from, its palette and its route."""

    code: str
    stamp: str
    palette: str | None
    route: Route
    label: str = VERIFIED  # as reported: the stored label, or its correction's
    marks: frozenset[str] = frozenset()  # keys of `MARKS`
    corrected: Correction | None = None  # what replaced the stored label (s59-t61)


def placements(route: Route) -> set[Placement]:
    """Every placement `route` holds."""
    # Hot: `reachable` calls this on every candidate, so a flat route skips the
    # height sums, which are all zero without rails or a level.
    if not route.rails and route.level is None:
        out: set[Placement] = set()
        for kind, _cell, rotation in route.tiles:
            out.add((kind, "rotation", rotation))
            out.add((kind, "rail", False))
            out.add((kind, "raised", False))
        return out
    ends = {i for index, _, _ in route.rails for i in (index, index + 1)}
    out = set()
    for i, ((kind, _cell, rotation), height) in enumerate(
        zip(route.tiles, route.heights, strict=True)
    ):
        out.add((kind, "rotation", rotation))
        out.add((kind, "rail", i in ends))
        out.add((kind, "raised", height > 0))
    return out


def route_of(row: dict) -> Route:
    """A deliver.json row's route, from whichever layout wrote it."""
    tiles = tuple(
        (TileKind[kind], HexVector(y=y, x=x), rotation) for kind, (y, x), rotation in row["tiles"]
    )
    if "rails" in row:
        rails = tuple((r["from"], r["direction"], r["drop"]) for r in row["rails"])
    elif row.get("rail"):  # s55's first rail runs: one rail, out of the launch pad
        rails = ((0, row["rail"]["direction"], row["rail"]["drop"]),)
    else:
        rails = ()
    # A level route's first two tiles stand on the level; only that the level exists
    # matters for heights, not where its centre is.
    level = HexVector(y=0, x=0) if any(k in LEVEL_DROPS for k, _, _ in tiles) else None
    route = Route(tiles, rails, level)
    if "heights" in row and list(route.heights) != list(row["heights"]):
        raise ValueError(f"{row.get('code')}: heights {row['heights']} != {list(route.heights)}")
    return route


def handed_out(root: Path, since: str | None = None) -> Iterator[HandedOut]:
    """The handed-out courses under `root`, oldest run first; runs before `since` skipped.
    Each label is read through `label_corrections`, with the correction's bucket."""
    for path in sorted(root.glob("*/deliver.json")):
        stamp = path.parent.name
        if since is not None and stamp < since:
            continue
        manifest = json.loads(path.read_text())
        if str(manifest.get("grader", "")).startswith("failed"):
            continue
        codes = set(manifest.get("delivered", []))
        for row in manifest.get("rows", []):
            if row.get("code") in codes:
                label, fix = reported_label(row["code"], row.get("label", VERIFIED))
                yield HandedOut(
                    row["code"],
                    stamp,
                    manifest.get("palette"),
                    route_of(row),
                    label,
                    reported_marks(marks_of(row), fix),
                    fix,
                )


def reachable(
    inventory: Inventory,
    *,
    max_middle: int,
    max_rails: int,
    plate_offsets: Sequence[tuple[int, int]] = STANDARD_SQUARE,
) -> set[Placement]:
    """Every placement some VALID route within `inventory` holds.

    Walks the search's unchecked candidates (rails and levels on) and checks a route
    only when it would add a placement not yet witnessed, so the checker runs a few
    hundred times, not once per route.
    """
    witnessed: set[Placement] = set()
    for route in _candidates(
        inventory, _plates(plate_offsets), max_middle, True, max_rails, 0, True
    ):
        new = placements(route) - witnessed
        if new and _is_valid(route, inventory, plate_offsets):
            witnessed |= new
    return witnessed


def seen_placements(
    root: Path, since: str | None = None, labels: frozenset[str] | None = None
) -> set[Placement]:
    """Every placement a handed-out course under `root` has held; with `labels`, only
    courses handed out under one of them."""
    seen: set[Placement] = set()
    for course in handed_out(root, since):
        if labels is None or course.label in labels:
            seen |= placements(course.route)
    return seen


def unverified_only(courses: Iterable[HandedOut]) -> set[Placement]:
    """The placements only unverified-valid courses hold: covered, not seen to finish."""
    every: set[Placement] = set()
    verified: set[Placement] = set()
    for course in courses:
        held = placements(course.route)
        every |= held
        if course.label == VERIFIED:
            verified |= held
    return every - verified


def missing(
    root: Path,
    inventory: Inventory,
    *,
    since: str | None = None,
    max_middle: int = 2,
    max_rails: int = 1,
) -> set[Placement]:
    """The wanted placements no handed-out course has held: the table's `-` marks, as data."""
    wanted = reachable(inventory, max_middle=max_middle, max_rails=max_rails)
    return wanted - seen_placements(root, since)


@dataclass(frozen=True)
class CoverPool:
    """What one walk found for the placements not yet seen (s57-t18).

    `missing` is the wanted set less what was seen (equal to `missing()`'s answer for
    the same depth). `routes` holds, per missing placement, up to `per` routes that the
    checker and validator call VALID and that `accept` and `check` pass, in walk order.
    `refused` holds the missing placements with VALID witnesses but none that passed
    `accept` and `check` within `tries` attempts.
    """

    missing: frozenset[Placement]
    routes: Mapping[Placement, tuple[Route, ...]]
    refused: frozenset[Placement]


def cover_pool(
    inventory: Inventory,
    seen: set[Placement],
    *,
    max_middle: int = 2,
    max_rails: int = 1,
    accept: Callable[[Route], bool] = lambda _r: True,
    check: Callable[[Route], bool] = lambda _r: True,
    per: int = 3,
    tries: int = 200,
    plate_offsets: Sequence[tuple[int, int]] = STANDARD_SQUARE,
) -> CoverPool:
    """One walk of the search (rails and levels on) for routes holding unseen placements.

    A route is checked only while some unseen placement it holds has fewer than `per`
    good routes and fewer than `tries` failed ones, so the checker runs a bounded
    number of times. `accept` is tried before the checker, `check` after it.
    """
    valid_for: set[Placement] = set()
    good: dict[Placement, list[Route]] = {}
    failed: Counter[Placement] = Counter()
    for route in _candidates(
        inventory, _plates(plate_offsets), max_middle, True, max_rails, 0, True
    ):
        new = placements(route) - seen
        open_ = {p for p in new if len(good.get(p, ())) < per and failed[p] < tries}
        if open_ and not accept(route):  # cheap, so not counted as a try
            open_ = set()
        if not open_ and new <= valid_for:
            continue
        if not _is_valid(route, inventory, plate_offsets):
            failed.update(open_)
            continue
        valid_for |= new
        if not open_:
            continue
        if check(route):
            for p in open_:
                good.setdefault(p, []).append(route)
        else:
            failed.update(open_)
    return CoverPool(
        missing=frozenset(valid_for),
        routes={p: tuple(rs) for p, rs in good.items()},
        refused=frozenset(valid_for - good.keys()),
    )


def greedy_cover(pool: CoverPool, n: int) -> list[tuple[Route, frozenset[Placement]]]:
    """Up to `n` routes from `pool`, each holding at least one placement no earlier pick
    holds: greedy set cover, the route holding the most still-uncovered placements
    first, walk order breaking ties. Each pick comes with the placements it newly covers."""
    order: dict[Route, int] = {}
    for rs in pool.routes.values():
        for r in rs:
            order.setdefault(r, len(order))
    left = set(pool.routes)
    picks: list[tuple[Route, frozenset[Placement]]] = []
    while left and len(picks) < n:
        best = max(order, key=lambda r: (len(placements(r) & left), -order[r]))
        gain = frozenset(placements(best) & left)
        if not gain:
            break
        picks.append((best, gain))
        left -= gain
        del order[best]
    return picks


def label(placement: Placement) -> str:
    """`KIND rN`, `KIND rail end`, `KIND raised`, ...: one placement as the table writes it."""
    kind, axis, value = placement
    return f"{kind.name} {_label(axis, value)}"


def _label(axis: str, value: int | bool) -> str:
    match axis:
        case "rotation":
            return f"r{value}"
        case "rail":
            return "rail end" if value else "no rail"
        case _:
            return "raised" if value else "ground"


def report(
    wanted: set[Placement],
    seen: set[Placement],
    kinds: Iterable[TileKind],
    shaky: set[Placement] = frozenset(),  # type: ignore[assignment]
) -> tuple[list[str], int]:
    """The table's lines and how many wanted placements are missing. A placement only
    unverified-valid courses hold (`shaky`) is marked `~`: covered, finish not seen."""
    lines = []
    missing = 0
    for kind in kinds:
        want = {p for p in wanted if p[0] is kind}
        if not want:
            lines.append(f"{kind.name:<22} the search places none")
            continue
        cells = []
        for axis in ("rotation", "rail", "raised"):
            for _, _, value in sorted(p for p in want if p[1] == axis):
                p = (kind, axis, value)
                mark = ("~" if p in shaky else "+") if p in seen else "-"
                missing += mark == "-"
                cells.append(f"{mark}{_label(axis, value)}")
        have = len(want & seen)
        lines.append(f"{kind.name:<22} {have:>2}/{len(want):<2} " + " ".join(cells))
    return lines, missing


def main(argv: list[str] | None = None, *, root: Path = DELIVER_ROOT) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--since", default=None, help="only runs stamped at or after STAMP")
    parser.add_argument("--palette", default="vertical-starter", choices=sorted(SETS))
    parser.add_argument(
        "--max-pieces",
        type=int,
        default=2,
        help="middle pieces the search may place (wanted placements)",
    )
    parser.add_argument(
        "--max-rails",
        type=int,
        default=1,
        help="rails per route searched (2 finds no more placements, 6x slower)",
    )
    parser.add_argument(
        "--palettes",
        type=int,
        default=0,
        help="also want this many palettes other than the set, each with a code",
    )
    args = parser.parse_args(argv)
    inventory = SETS[args.palette]

    courses = list(handed_out(root, args.since))
    seen: set[Placement] = set()
    for course in courses:
        seen |= placements(course.route)
    shaky = unverified_only(courses)
    wanted = reachable(inventory, max_middle=args.max_pieces, max_rails=args.max_rails)
    kinds = sorted(inventory.tiles, key=lambda k: k.value)

    runs = len({c.stamp for c in courses})
    unverified = [c for c in courses if c.label != VERIFIED]
    hidden = sum(1 for c in unverified if GOAL_HIDDEN in c.marks)
    switch = sum(1 for c in courses if SWITCH_ONE_MARBLE in c.marks)
    print(
        f"{len(courses)} handed-out course(s) from {runs} deliver run(s) under {root}"
        + (f" since {args.since}" if args.since else "")
        + f": {len(courses) - len(unverified)} verified, {len(unverified)} unverified valid"
        + (f" ({hidden} {MARKS[GOAL_HIDDEN]})" if hidden else "")
        + (f"; {switch} {MARKS[SWITCH_ONE_MARBLE]}" if switch else "")
    )
    lines, missing = report(wanted, seen, kinds, shaky)
    print("\n".join(lines))
    extra = sorted(
        (p for p in seen - wanted if p[0] in inventory.tiles),
        key=lambda p: (p[0].value, p[1], p[2]),
    )
    if extra:
        print(
            "seen beyond the searched depth: "
            + ", ".join(f"{k.name} {_label(a, v)}" for k, a, v in extra)
        )

    want_shaky = sorted(shaky & wanted, key=lambda p: (p[0].value, p[1], p[2]))
    if want_shaky:
        print(
            "covered by unverified-valid courses only (rules pass, finish not seen): "
            + ", ".join(label(p) for p in want_shaky)
        )
    for c in unverified:
        fix = c.corrected
        note = f" (corrected from {fix.stored}: {fix.decided_by})" if fix else ""
        print(f"  unverified: {c.code} ({c.stamp}){mark_words(c.marks)}{note}")

    status = 0
    print(
        "coverage: MET"
        if missing == 0
        else f"coverage: {missing} of {len(wanted)} placements missing"
    )
    if missing:
        status = 1
    others = sorted({c.palette for c in courses if c.palette and c.palette != inventory.name})
    print(f"palettes: {len(others)} other than the set with a handed-out code")
    for name in others:
        print(f"  {name}")
    if args.palettes:
        met = len(others) >= args.palettes
        print("palettes: MET" if met else f"palettes: {len(others)} of {args.palettes}")
        if not met:
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
