# Path: traxgen/scripts/probe_level_miss.py
"""Level courses whose marble should miss where the camera can see it (s58-t4).

    uv run python -m scripts.probe_level_miss             # build and write, no upload
    uv run python -m scripts.probe_level_miss --upload    # also upload new candidates (at most 10)
    uv run python -m scripts.probe_level_miss --judge     # grade each candidate's newest saved run

deliver's grader plays a planted miss in every boot (`NEJM79WSO7`, a ground course).
No level miss has been labelled, so the trail reader's level path (D129: the pad's
trail ends in a drop piece, the CATCH below is a second origin) and D134's earlier
frames have never met a level course known to miss. These are candidates for one.

Each candidate is a VALID level route from the search (`route_search`, the level
starts only), Colby's set, with one thing changed so its marble should miss:

- `catch_turned`: the CATCH turned two sides away from the way to its goal, so the
  marble leaves it onto two cells of bare plate off the level;
- `curve_closed`: the CURVE after the CATCH turned to meet the marble with a side
  that has no track (CURVE sides 1 and 5), a cell short of the goal;
- `goal_turned`: the goal rail after the CATCH turned one step past the way it
  catches, `NEJM79WSO7`'s miss (#81) at the foot of a level;
- `rail_rises`: a rail-fed level with its launch pad 1 below the drop piece, the
  height s55-t26 played and saw bounce back (s55-t28, D128).

Every candidate's goal is in clear view: `occlusion_census.hidden_by` finds nothing
over it and the trail reader takes the course (`trail.trail_layout`). Where the
miss should show off the route (the bare cells past a turned CATCH, a closed
curve's cell), nothing is drawn over those cells either.

The track rules (`check_course`) refuse every candidate, as they refuse
`NEJM79WSO7`: a change that makes the marble miss on purpose is one the rules know
about. So the rules alone reject each one; what the grader's check adds is that the
trail reader, or the burst where the trail is unread, must not call it finished.

Output: screenshots/level_miss/<name>.course and candidates.json, each row with the
course's sha256, its rules verdict and the reading it is expected to get.
`--upload` keeps the code of any candidate whose bytes match a row already on disk.
`--judge` reads `screenshots/finish_frames/<code>/`, newest run, through deliver's
own planted-miss grade (`deliver.grade_planted_miss`) and prints whether each would
pass as the boot's planted miss.
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from scripts.occlusion_census import Goal, goals_of, hidden_by, hiders, reader_refusal
from scripts.probe_trail_cases import MISS_TURN, newest_run, side_gap
from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.ring_board import is_buildable, under_toolbar
from traxgen.route_search import (
    CATCH_EXIT,
    LEVEL_CELLS,
    Route,
    _starts,  # the search's starts, so only its level starts are walked
    course_of,
)
from traxgen.serializer import serialize_course
from traxgen.track_graph import CURVE_TRACKS, TrackStatus, check_course
from traxgen.types import TileKind
from traxgen.validator import Severity, validate

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "level_miss"
MANIFEST = OUT_DIR / "candidates.json"
FRAMES = Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"
SET = PRO_VERTICAL_STARTER_SET
PLATES = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)
MAX_UPLOADS = 10

Cell = tuple[int, int]
# A changed route, and the cells where its miss should be seen (checked in clear view).
Made = tuple[Route, tuple[HexVector, ...]]


def usable(cell: HexVector) -> bool:
    """A cell the marble may roll onto in view: buildable, and not under the toolbar."""
    return is_buildable(PLATES, cell) and not under_toolbar(cell)


def level_cells(route: Route) -> set[HexVector]:
    """The level's footprint (its pillars included) above the ground."""
    assert route.level is not None
    return {route.level + HexVector(y=y, x=x) for y, x in LEVEL_CELLS}


def with_tile(route: Route, index: int, rotation: int) -> Route:
    tiles = list(route.tiles)
    kind, cell, _ = tiles[index]
    tiles[index] = (kind, cell, rotation)
    return dataclasses.replace(route, tiles=tuple(tiles))


# --- The four ways to miss ---------------------------------------------------------


def turn_catch(route: Route) -> Made | None:
    """The CATCH (tile 2) turned so the marble leaves it two sides away from the way to
    its goal, onto two cells of bare plate off the level and off the route."""
    _, spot, rotation = route.tiles[2]
    out = (rotation + CATCH_EXIT) % 6
    taken = level_cells(route) | {c for _, c, _ in route.tiles}
    for way in range(6):
        if side_gap(way, out) != 2:
            continue
        path = (spot.neighbor(way), spot.neighbor(way).neighbor(way))
        if any(c in taken or not usable(c) for c in path):
            continue
        return with_tile(route, 2, (way - CATCH_EXIT) % 6), path
    return None


def close_curve(route: Route) -> Made | None:
    """The CURVE after the CATCH turned to meet the marble with a side that has no track.

    Only where the curve turned the marble one side (a gentle curve): the goal is then
    about 1.3 cells from where the marble stops, against about 0.9 for a sharp one.
    """
    kind, cell, _ = route.tiles[3]
    if kind is not TileKind.CURVE:
        return None
    travel = (route.tiles[2][2] + CATCH_EXIT) % 6
    goal = route.tiles[4][1]
    leave = next(d for d in range(6) if cell.neighbor(d) == goal)
    if side_gap(leave, travel) != 1:
        return None
    rotation = min(r for r in range(6) if (travel + 3 - r) % 6 not in CURVE_TRACKS)
    return with_tile(route, 3, rotation), (cell,)


def turn_goal(route: Route) -> Made | None:
    """The goal rail turned MISS_TURN steps past the rotation that catches (NEJM79WSO7's miss)."""
    kind, _, rotation = route.tiles[-1]
    if kind is not TileKind.GOAL_RAIL:
        return None
    return with_tile(route, len(route.tiles) - 1, (rotation + MISS_TURN) % 6), ()


def raise_rail(route: Route) -> Made | None:
    """The rail-fed launch pad set 1 lower, so its rail rises 1 onto the drop piece."""
    if route.level_tiles != (1,) or len(route.rails) != 1:
        return None
    ((index, direction, fall),) = route.rails
    if fall != 0:
        return None
    return dataclasses.replace(route, rails=((index, direction, -1),)), ()


@dataclass(frozen=True)
class Miss:
    """One way to make a VALID level route miss."""

    name: str
    how: str  # what makes the marble miss
    expect: str  # the reading it should get when played
    drops: tuple[TileKind, ...]  # built once per drop piece
    rails: bool  # the base route is rail-fed
    middle: int  # ground pieces between the CATCH and the goal in the base route
    make: Callable[[Route], Made | None]


MISSES = (
    Miss(
        "catch_turned",
        "the CATCH is turned two sides away from its goal, so the marble leaves it onto bare plate",
        "the pad's trail ends in the drop piece; the CATCH's trail is seen ending outside"
        " the goal: not finished, by trail",
        (TileKind.DROP, TileKind.SPIRAL, TileKind.THREE_ENTRANCE_FUNNEL), False, 0, turn_catch,
    ),
    Miss(
        "curve_closed",
        "the CURVE after the CATCH meets the marble with a side that has no track",
        "the CATCH's trail is seen ending a cell short of the goal: not finished, by trail",
        (TileKind.DROP,), False, 1, close_curve,
    ),
    Miss(
        "goal_turned",
        "the goal rail after the CATCH is turned one step past the way it catches (#81)",
        "the CATCH's trail reaches the goal rail against its catch: unread, earlier frames"
        " not asked (#81); the burst decides, and must say not finished",
        (TileKind.DROP,), False, 0, turn_goal,
    ),
    Miss(
        "rail_rises",
        "the launch pad stands 1 below the drop piece, so its rail rises 1 and the marble"
        " bounces back (s55-t26)",
        "the pad's trail is seen ending on its rail, short of the drop piece: not finished,"
        " by trail",
        (TileKind.DROP,), True, 0, raise_rail,
    ),
)


# --- Building ------------------------------------------------------------------------


def level_routes(rails: bool, max_middle: int) -> Iterator[Route]:
    """The search's level routes on the standard square, unchecked, in walk order."""
    for (what, _), routes in _starts(SET, PLATES, max_middle, rails, 1, 0, True):
        if what == "level":
            yield from routes()


def errors(course: Course) -> list[str]:
    """The validator's ERROR rules on `course` against Colby's set."""
    return sorted({v.rule for v in validate(course, SET) if v.severity is Severity.ERROR})


def hidden(course: Course, cells: Sequence[HexVector] = ()) -> dict[Cell, tuple[str, ...]]:
    """What is drawn over each goal of `course`, and over each of `cells` at ground level;
    only the ones something hides."""
    things = hiders(course)
    looks = [*goals_of(course), *(Goal(TileKind.GOAL_RAIL, (c.y, c.x), 0, 0) for c in cells)]
    found = {g.cell: hidden_by(g, things) for g in looks}
    return {cell: what for cell, what in found.items() if what}


def in_view(course: Course, cells: Sequence[HexVector] = ()) -> bool:
    """The trail reader takes `course`, and nothing is drawn over its goal or `cells`."""
    return reader_refusal(course) is None and not hidden(course, cells)


@dataclass(frozen=True)
class Candidate:
    name: str
    miss: Miss
    base: Route  # the VALID route it was made from
    route: Route
    seen: tuple[HexVector, ...]  # where the miss should show, off the route

    @property
    def course(self) -> Course:
        return course_of(self.route, plate_offsets=STANDARD_SQUARE, title=f"traxgen-lm-{self.name}")

    @property
    def data(self) -> bytes:
        return serialize_course(self.course)

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.data).hexdigest()


def first_candidate(miss: Miss, drop: TileKind) -> Candidate | None:
    """The first level route in walk order, built with `drop`, that is VALID with its goal
    in clear view, and that `miss.make` turns into a course still in clear view."""
    size = 4 + miss.middle  # pad, drop piece, CATCH, the middle, the goal
    for base in level_routes(miss.rails, 2 + miss.middle):
        if len(base.tiles) != size or base.tiles[1][0] is not drop:
            continue
        if bool(base.rails) != miss.rails:
            continue
        made = miss.make(base)
        if made is None:
            continue
        route, seen = made
        course = course_of(base, plate_offsets=STANDARD_SQUARE)
        if check_course(course).status is not TrackStatus.VALID or errors(course):
            continue
        if not in_view(course):
            continue
        cand = Candidate(f"{drop.name.lower()}_{miss.name}", miss, base, route, seen)
        if in_view(cand.course, seen) and not errors(cand.course):
            return cand
    return None


@cache
def build_candidates() -> tuple[Candidate, ...]:
    """One candidate per miss and drop piece, in MISSES order; a pair with none is left out."""
    found = (first_candidate(m, d) for m in MISSES for d in m.drops)
    return tuple(c for c in found if c is not None)


# --- Writing, uploading, judging -----------------------------------------------------


def _cell(c: HexVector) -> list[int]:
    return [c.y, c.x]


def manifest_row(c: Candidate) -> dict[str, object]:
    verdict = check_course(c.course)
    assert c.route.level is not None
    return {
        "name": c.name,
        "file": f"{c.name}.course",
        "sha256": c.sha256,
        "bytes": len(c.data),
        "miss": c.miss.how,
        "expect": c.miss.expect,
        "declared": "never finished",
        "level": _cell(c.route.level),
        "tiles": [[k.name, _cell(cell), r] for k, cell, r in c.route.tiles],
        "rails": [list(r) for r in c.route.rails],
        "heights": list(c.route.heights),
        # The VALID route it was made from: the one tile or rail that differs is the miss.
        "base_tiles": [[k.name, _cell(cell), r] for k, cell, r in c.base.tiles],
        "base_rails": [list(r) for r in c.base.rails],
        "seen_cells": [_cell(s) for s in c.seen],
        "base_checker": check_course(course_of(c.base, plate_offsets=STANDARD_SQUARE)).status.value,
        "checker": verdict.status.value,
        "checker_reason": verdict.reason,
        "hidden": {f"{y},{x}": list(w) for (y, x), w in hidden(c.course, c.seen).items()},
        "reader_refusal": reader_refusal(c.course),
    }


def publish(
    cands: Sequence[Candidate],
    *,
    known: Mapping[str, str],
    upload: Callable[[bytes], str] | None = None,
    limit: int = MAX_UPLOADS,
) -> list[dict[str, object]]:
    """A manifest row per candidate. A candidate whose bytes a code already names keeps
    it; with `upload`, the others are uploaded, at most `limit` of them."""
    rows, spent = [], 0
    for c in cands:
        row = manifest_row(c)
        if c.sha256 in known:
            row["code"] = known[c.sha256]
        elif upload is not None and spent < limit:
            row["code"] = upload(c.data)
            spent += 1
        rows.append(row)
    return rows


def judge(rows: Sequence[dict[str, object]], frames_root: Path = FRAMES) -> list[str]:
    """One line per candidate: would its newest saved run pass as the boot's planted miss?"""
    from scripts.deliver import Candidate as Played
    from scripts.deliver import grade_planted_miss
    from traxgen.parser import parse_course

    out = []
    for row in rows:
        name, code = str(row["name"]), row.get("code")
        data = (OUT_DIR / str(row["file"])).read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            out.append(f"{name}: course file does not match the manifest's sha256")
            continue
        run = newest_run(frames_root / str(code)) if code else None
        if run is None:
            out.append(f"{name} {code}: no saved run")
            continue
        record = json.loads((run / "frames.json").read_text())
        played = Played(name, None, parse_course(data), data)  # type: ignore[arg-type]
        problems, v = grade_planted_miss(played, run, record)
        word = "ok" if not problems else "FAILS"
        out.append(
            f"{name} {code} [{run.name}]: {word} as a planted miss; verdict {v['verdict']}"
            f" ({v['source']}); label {v.get('label')} ({v.get('label_reason')})"
        )
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true", help="upload new candidates (at most 10)")
    parser.add_argument("--judge", action="store_true", help="grade each candidate's newest run")
    args = parser.parse_args(argv)

    on_disk = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else []
    if args.judge:
        for line in judge(on_disk):
            print(line)
        return 0

    known = {str(r["sha256"]): str(r["code"]) for r in on_disk if r.get("code")}
    upload = None
    if args.upload:
        from traxgen.uploader import upload_course_with_retry

        def upload(data: bytes) -> str:
            return upload_course_with_retry(data)[0]

    cands = build_candidates()
    rows = publish(cands, known=known, upload=upload)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for c, row in zip(cands, rows, strict=True):
        (OUT_DIR / str(row["file"])).write_bytes(c.data)
        print(
            f"{c.name}: level {row['level']} rules {row['checker']} ({row['checker_reason']})"
            f" sha256 {str(row['sha256'])[:12]} {row.get('code', '')}"
        )
    MANIFEST.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"manifest: {MANIFEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
