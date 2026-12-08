# Path: traxgen/scripts/probe_hidden_miss.py
"""Level courses whose goal is hidden and whose marble stops short of it (s58-t30).

    uv run python -m scripts.probe_hidden_miss            # build and write, no upload
    uv run python -m scripts.probe_hidden_miss --upload   # also upload new candidates (at most 8)
    uv run python -m scripts.probe_hidden_miss --judge    # read each candidate's newest saved run
    uv run python -m scripts.probe_hidden_miss --cut      # the bases' played runs, cut short

D134 lets earlier frames upgrade a run to verified when the last frame cannot tell:
the trail's last growth lies inside the goal's circle (`trail.IN_GOAL_PX`) and came
from outside it (`trail.earlier_frames`). s58-t23 found that on courses whose goal is
drawn under the level, that last growth was the hidden marble vanishing at its rest,
not the trail arriving. The premise under test: growth inside the goal's circle means
the marble arrived. These courses put a marble at rest near a hidden goal, not in it.

**The bases.** The three hidden-goal finishes s58-t23 checked by eye, rebuilt byte
for byte from their routes: `MZUAK96LU6` (a pad on the level, the funnel),
`TV7WBR7QUI` (a rail onto the spiral) and `XM353ZDJNJ` (a rail onto the funnel). Each
drops into a CATCH at (-3,4), whose marble leaves east onto a GOAL_RAIL at (-3,5), on
the ground, drawn under the drop piece. The reader calls that goal hidden
(`trail.layout_and_hidden`), so the last frame cannot tell and earlier frames are
always asked. On screen the goal's circle reaches past the boundary with the CATCH's
cell and over the drop piece itself; `geometry` measures both.

**Cut short** (`--cut`, offline): earlier frames alone on each base's own played run,
as if the marble had gone out of view after each frame. A verified while the marble is
still on its way to the goal is the premise failing on a run already on disk.

**The changes**, one tile turned each:
- `goal_turned<k>`: the goal rail turned k steps past the way it catches. The marble
  meets a rail it cannot enter; where it stops depends on which way the rail lies.
- `catch_under_level`: the CATCH turned to let the marble out west, under the
  see-through level, toward its centre. If the trail there is too faint to count,
  the last growth the reader sees is the drop piece's, inside the goal's circle: what
  `--cut` reads.
- `catch_away`: the CATCH turned to let the marble out south-east onto bare plate,
  away from the goal: a control. Its first cell is drawn under the level's edge, its
  second in view.

The track rules refuse every candidate, as s58-t4 found for its level misses: a miss
made on purpose is one the rules know about. So D134 labels each rejected whatever
the frames say. What each tests is the earlier-frames reading on its own: a verified
there is that reading fooled, held back today only by the rules.

Output: screenshots/hidden_miss/<name>.course and candidates.json, each row with the
sha256, the rules verdict, what hides the goal, the geometry, and the earlier-frames
reading it is expected to get alone. `--judge` reads screenshots/finish_frames/<code>/,
newest run, and prints the earlier-frames reading alone and the D134 label.
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from functools import cache
from pathlib import Path

from scripts.eval_hidden_miss import level_hidden
from scripts.occlusion_census import goals_of, hidden_by, hiders
from scripts.probe_level_miss import hidden
from scripts.probe_trail_cases import newest_run
from traxgen import trail
from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course
from traxgen.hex import HexVector
from traxgen.route_search import CATCH_EXIT, Route, course_of
from traxgen.serializer import serialize_course
from traxgen.track_graph import check_course
from traxgen.types import TileKind

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "hidden_miss"
MANIFEST = OUT_DIR / "candidates.json"
FRAMES = Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"
DELIVER = Path(DEFAULT_SCREENSHOT_DIR) / "deliver"
MAX_UPLOADS = 8

Point = tuple[float, float]

LEVEL = HexVector(y=-3, x=2)
CATCH_CELL = HexVector(y=-3, x=4)
GOAL_CELL = HexVector(y=-3, x=5)
GOAL_INDEX, CATCH_INDEX = 3, 2


@dataclass(frozen=True)
class Base:
    """A hidden-goal finish handed out verified on 2026-12-07 and checked by eye (s58-t23)."""

    name: str
    code: str
    played: str  # the deliver run it was played in: screenshots/deliver/<played>/<code>/
    title: str  # deliver's title for it, so its bytes rebuild to the course played
    sha256: str  # the course played, as deliver.json records it
    route: Route

    @property
    def run(self) -> Path:
        return DELIVER / self.played / self.code


Tile = tuple[TileKind, HexVector, int]
# Off the level: a launch pad 2 cells south-east of the drop piece, its rail falling 0.
RAIL_FED: tuple[Tile, ...] = ((TileKind.STARTER, HexVector(y=-1, x=4), 0),)


def _route(
    start: tuple[Tile, ...], drop: TileKind, drop_rotation: int,
    rails: tuple[tuple[int, int, int], ...], up: tuple[int, ...],
) -> Route:
    """The layout all three share: the drop piece over a CATCH at (-3,4), out east to the goal."""
    return Route(
        (
            *start,
            (drop, CATCH_CELL, drop_rotation),
            (TileKind.CATCH, CATCH_CELL, 4),
            (TileKind.GOAL_RAIL, GOAL_CELL, 1),
        ),
        rails, LEVEL, up,
    )


BASES = (
    Base(
        "funnel", "MZUAK96LU6", "20261207-224309", "traxgen-deliver-1",
        "922d2e971dc2bf441c7e44efc6e43f1729e580bdab60efc5c7dddc7f68b0c847",
        _route(((TileKind.STARTER, HexVector(y=-3, x=3), 0),),
               TileKind.THREE_ENTRANCE_FUNNEL, 1, (), (0, 1)),
    ),
    Base(
        "spiral", "TV7WBR7QUI", "20261207-231939", "traxgen-deliver-5",
        "608f7091c01e2381ac68bd19223490d89c51224f14ea2f0acb9321f4da525dbd",
        _route(RAIL_FED, TileKind.SPIRAL, 0, ((0, 2, 0),), (1,)),
    ),
    Base(
        "rail_funnel", "XM353ZDJNJ", "20261207-231939", "traxgen-deliver-6",
        "59ec34da46a695c0e127ac957037e8ed6e2e8e99a3ca990d2cd5f4063bfb7765",
        _route(RAIL_FED, TileKind.THREE_ENTRANCE_FUNNEL, 1, ((0, 2, 0),), (1,)),
    ),
)


class Frames(StrEnum):
    """What `trail.earlier_frames` alone is expected to say on a played candidate."""

    VERIFIED = "verified"  # fooled: the marble is not in the goal
    NONE = "none"


# Every candidate misses, so a verified from earlier frames alone is always wrong.
IF_VERIFIED = (
    "the marble is not in the goal: a verified from earlier frames alone is that reading"
    " fooled, and only the rules (which refuse the course) keep the label rejected"
)


def with_rotation(route: Route, index: int, rotation: int) -> Route:
    tiles = list(route.tiles)
    kind, cell, _ = tiles[index]
    tiles[index] = (kind, cell, rotation)
    return dataclasses.replace(route, tiles=tuple(tiles))


@dataclass(frozen=True)
class Change:
    """One tile turned, so the marble stops short of its hidden goal."""

    name: str
    how: str  # what makes the marble miss
    expect: Frames  # earlier frames alone, on a played run
    why: str  # why that reading is expected
    index: int  # the tile turned
    rotation: Callable[[int], int]  # its new rotation, from the base's
    out: int | None = None  # a turned CATCH's way out (world direction)

    def apply(self, route: Route) -> Route:
        return with_rotation(route, self.index, self.rotation(route.tiles[self.index][2]))

    def seen(self, route: Route) -> tuple[HexVector, ...]:
        """Where the miss should show off the route: the two cells a turned CATCH lets the
        marble out onto. A turned goal's miss is in the goal's own cell."""
        if self.out is None:
            return ()
        spot = route.tiles[self.index][1]
        return (spot.neighbor(self.out), spot.neighbor(self.out).neighbor(self.out))


def goal_turned(k: int, expect: Frames, why: str) -> Change:
    return Change(
        f"goal_turned{k}",
        f"the goal rail is turned {k} step(s) past the way it catches, so the marble meets"
        " a rail it cannot enter",
        expect, why, GOAL_INDEX, lambda r: (r + k) % 6,
    )


def catch_out(name: str, out: int, how: str, expect: Frames, why: str) -> Change:
    return Change(name, how, expect, why, CATCH_INDEX, lambda _r: (out - CATCH_EXIT) % 6, out)


# The CATCH's ways out for the two catch changes (HEX_DIRECTIONS: 3 west, 5 south-east).
UNDER_LEVEL, AWAY = 3, 5

def deflected(axis: str) -> str:
    """Why a goal rail turned across the marble's way is expected to read none."""
    return (
        f"the rail lies along {axis}; a marble deflected along it, as YPMGLTUFEB's was after"
        " its CATCH (59 px out, in view), ends at a tip outside the circle (`rail_tips_px`);"
        " one stopped against the rail's side, as on the ground in s55-t2 (6-17 px), would"
        " read verified"
    )


CHANGES = {
    "goal_turned3": goal_turned(
        3, Frames.VERIFIED,
        "the rail's stopped end faces the CATCH, so the marble stops against it at the"
        " cells' boundary, inside the goal's circle (`boundary_px`)",
    ),
    **{
        f"goal_turned{k}": goal_turned(k, Frames.NONE, deflected(axis))
        for k, axis in ((1, "north-east to south-west"), (4, "north-east to south-west"),
                        (2, "north-west to south-east"), (5, "north-west to south-east"))
    },
    "catch_under_level": catch_out(
        "catch_under_level", UNDER_LEVEL,
        "the CATCH lets the marble out west, under the see-through level, toward its centre",
        Frames.NONE,
        "a trail under the level was drawn above the reader's threshold on E6YBPSFZ9B, except"
        " where it crossed the level's frame, so the last growth is out under the level"
        " (`miss_cells_px`). If it is too faint to count, the last growth is the drop"
        " piece's, drawn inside the circle (`drop_px`): `--cut` shows whether that alone"
        " reads verified on the base's own played run",
    ),
    "catch_away": catch_out(
        "catch_away", AWAY,
        "the CATCH lets the marble out south-east onto bare plate, away from the goal",
        Frames.NONE,
        "a control: the marble rolls out of the circle, past the level's edge into view"
        " (`miss_cells_hidden_by`), its last growth far outside (`miss_cells_px`)",
    ),
}

# Which change on which base, in build order. Goal turns on one base only: the marble
# leaves the same CATCH either way, so the drop piece does not change where it stops.
# The under-level change on two drop pieces, since there the drop piece's own growth
# may decide: the funnel whose played run, cut short as the marble dropped, already
# reads verified, and the spiral, whose cut does not (`--cut`). The control only on the
# pad-on-level base: on the rail-fed ones its two cells hold the rail and the pad.
PLAN: tuple[tuple[str, str], ...] = (
    *(("funnel", f"goal_turned{k}") for k in range(1, 6)),
    ("funnel", "catch_away"),
    ("rail_funnel", "catch_under_level"),
    ("spiral", "catch_under_level"),
)


@dataclass(frozen=True)
class Candidate:
    base: Base
    change: Change

    @property
    def name(self) -> str:
        return f"{self.base.name}_{self.change.name}"

    @property
    def route(self) -> Route:
        return self.change.apply(self.base.route)

    @property
    def seen(self) -> tuple[HexVector, ...]:
        return self.change.seen(self.route)

    @property
    def course(self) -> Course:
        return course_of(self.route, plate_offsets=STANDARD_SQUARE, title=f"traxgen-hm-{self.name}")

    @property
    def data(self) -> bytes:
        return serialize_course(self.course)

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.data).hexdigest()


def base_course(base: Base) -> Course:
    """The base as deliver built it: same title, same bytes as the course played."""
    return course_of(base.route, plate_offsets=STANDARD_SQUARE, title=base.title)


@cache
def build_candidates() -> tuple[Candidate, ...]:
    """The PLAN's candidates; raises if a base no longer rebuilds to the course played."""
    bases = {b.name: b for b in BASES}
    for b in BASES:
        found = hashlib.sha256(serialize_course(base_course(b))).hexdigest()
        if found != b.sha256:
            raise RuntimeError(f"base {b.code} rebuilt to sha256 {found}, not {b.sha256}")
    return tuple(Candidate(bases[b], CHANGES[c]) for b, c in PLAN)


# --- Geometry: where things are drawn, against the goal's circle --------------------


def _px(a: Point, b: Point) -> float:
    return round(math.dist(a, b), 1)


def _point(cell: HexVector, height: int = 0) -> Point:
    return trail.screen_point((cell.y, cell.x), height)


def geometry(c: Candidate) -> dict[str, object]:
    """Screen distances to the goal's point, each against `trail.IN_GOAL_PX`."""
    layout, _ = trail.layout_and_hidden(c.course)
    goal, catch = _point(GOAL_CELL), _point(CATCH_CELL)
    ((drop_cell, drop_height),) = layout.drops
    out: dict[str, object] = {
        "in_goal_px": trail.IN_GOAL_PX,
        "drop_px": _px(trail.screen_point(drop_cell, drop_height), goal),
        "boundary_px": _px(((catch[0] + goal[0]) / 2, (catch[1] + goal[1]) / 2), goal),
        "catch_px": _px(catch, goal),
    }
    if c.change.index == GOAL_INDEX:
        rotation = c.route.tiles[GOAL_INDEX][2]
        opening = (rotation + 2) % 6  # the side its catching end opens on
        # Each end of the rail: half a cell step from the goal's point, along its axis.
        out["rail_tips_px"] = [
            round(_px(_point(GOAL_CELL.neighbor(d)), goal) / 2, 1)
            for d in (opening, (opening + 3) % 6)
        ]
    if c.seen:
        out["miss_cells_px"] = [_px(_point(s), goal) for s in c.seen]
    return out


# --- Writing, uploading -------------------------------------------------------------


def _cell(c: HexVector) -> list[int]:
    return [c.y, c.x]


def manifest_row(c: Candidate) -> dict[str, object]:
    verdict = check_course(c.course)
    _, reader = trail.layout_and_hidden(c.course)
    things = hiders(c.course)
    over = hidden(c.course, c.seen)
    return {
        "name": c.name,
        "file": f"{c.name}.course",
        "sha256": c.sha256,
        "bytes": len(c.data),
        "base": c.base.code,
        "base_sha256": c.base.sha256,
        "miss": c.change.how,
        "level": _cell(LEVEL),
        "tiles": [[k.name, _cell(cell), r] for k, cell, r in c.route.tiles],
        "rails": [list(r) for r in c.route.rails],
        "base_tiles": [[k.name, _cell(cell), r] for k, cell, r in c.base.route.tiles],
        "checker": verdict.status.value,
        "checker_reason": verdict.reason,
        # The reader's hidden goals: earlier frames are asked whatever the last frame says.
        "reader_hidden": [list(g) for g in reader],
        "level_hidden": [list(g) for g in level_hidden(c.course)],
        "goal_hidden_by": [list(hidden_by(g, things)) for g in goals_of(c.course)],
        "miss_cells": [_cell(s) for s in c.seen],
        "miss_cells_hidden_by": [list(over.get((s.y, s.x), ())) for s in c.seen],
        "geometry": geometry(c),
        "expect_earlier_frames": c.change.expect.value,
        "expect_why": c.change.why,
        "expect_label": "rejected",
        "if_verified": IF_VERIFIED,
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


# --- Judging a played run ------------------------------------------------------------


@dataclass(frozen=True)
class Growth:
    """The trail's last growth (`trail.growth`), against the goal's circle."""

    frame: int
    pixels: int
    inside: float  # share within IN_GOAL_PX of the goal's point
    centre_px: float  # its centroid's distance from the goal's point


def last_growth(before: bytes, shots: Sequence[bytes], goal: Point) -> Growth | None:
    grew = trail.growth(before, shots)
    growing = [i for i, px in enumerate(grew) if px]
    if not growing:
        return None
    i = growing[-1]
    px = grew[i]
    inside = sum(1 for q in px if math.dist(q, goal) <= trail.IN_GOAL_PX) / len(px)
    centre = (sum(q[0] for q in px) / len(px), sum(q[1] for q in px) / len(px))
    return Growth(i, len(px), round(inside, 2), _px(centre, goal))


@dataclass(frozen=True)
class Judged:
    """One played run of a candidate."""

    alone: Frames | None  # earlier frames alone; None: never played
    reason: str  # earlier frames' reason when it said verified, else what it saw
    label: str  # D134's, as deliver labels the run
    label_reason: str
    burst: str

    @property
    def handed_out(self) -> bool:
        return self.label in {lab.value for lab in trail.HANDED_OUT}


def judge_run(course: Course, data: bytes, run: Path, record: dict[str, object]) -> Judged:
    """One played run: earlier frames alone (with the last growth), and the D134 label."""
    from scripts.deliver import Candidate as Played
    from scripts.deliver import judge as label

    v = label(Played("candidate", None, course, data), run, record)  # type: ignore[arg-type]
    if v["verdict"] == "no run":
        return Judged(None, str(v["source"]), str(v["label"]), str(v["label_reason"]), "-")
    n = int(record["frames"])  # type: ignore[arg-type]
    before = (run / "before.png").read_bytes()
    shots = [(run / f"after_{i:02d}.png").read_bytes() for i in range(n)]
    layout, _ = trail.layout_and_hidden(course)
    goal = layout.goals[0]
    alone = trail.earlier_frames(before, shots, layout)
    g = last_growth(before, shots, trail.screen_point(goal, dict(layout.heights).get(goal, 0)))
    seen = (
        "no growth" if g is None
        else f"last growth f{g.frame}, {g.pixels} px, {g.inside:.0%} in the circle,"
        f" centre {g.centre_px} px from the goal"
    )
    return Judged(
        Frames.NONE if alone is None else Frames.VERIFIED,
        seen if alone is None else f"{alone.reason}; {seen}",
        str(v["label"]), str(v["label_reason"]), str(v["burst"]),
    )


def judge(rows: Sequence[dict[str, object]], frames_root: Path = FRAMES) -> list[str]:
    """One line per candidate: its newest saved run, read by earlier frames alone and
    labelled as deliver labels it. FAILS when the label would hand it out."""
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
        j = judge_run(parse_course(data), data, run, record)
        alone = "never played" if j.alone is None else j.alone.value
        out.append(
            f"{name} {code} [{run.name}]: {'FAILS' if j.handed_out else 'ok'} as a planted miss;"
            f" earlier frames alone {alone} (expected {row.get('expect_earlier_frames', '-')}:"
            f" {j.reason}); label {j.label} ({j.label_reason}); burst {j.burst}"
        )
    return out


def cut_short(before: bytes, shots: Sequence[bytes], course: Course) -> list[str]:
    """Earlier frames alone on the run cut short after each frame from the second on: what
    it would say had the marble gone out of view right then. A verified while the marble
    is still on its way is the premise failing: growth in the circle that is not arrival."""
    layout, _ = trail.layout_and_hidden(course)
    out = []
    for k in range(2, len(shots) + 1):
        r = trail.earlier_frames(before, shots[:k], layout)
        said = "none" if r is None else f"verified ({r.reason})"
        out.append(f"cut after f{k - 1:02d}: {said}")
    return out


def print_cuts(bases: Sequence[Base] = BASES) -> None:
    """`cut_short` on each base's own played run, a finish handed out verified."""
    for b in bases:
        record = json.loads((b.run / "frames.json").read_text())
        n = int(record["frames"])
        before = (b.run / "before.png").read_bytes()
        shots = [(b.run / f"after_{i:02d}.png").read_bytes() for i in range(n)]
        print(f"{b.name} {b.code} ({n} frames, {b.run}):")
        for line in cut_short(before, shots, base_course(b)):
            print(f"  {line}")


def play_command(rows: Sequence[dict[str, object]]) -> str | None:
    codes = [str(r["code"]) for r in rows if r.get("code")]
    if not codes:
        return None
    return "uv run python -m scripts.probe_finish_frames --link " + " ".join(codes)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true", help="upload new candidates (at most 8)")
    parser.add_argument("--judge", action="store_true", help="read each candidate's newest run")
    parser.add_argument(
        "--cut", action="store_true", help="earlier frames alone on each base's run, cut short"
    )
    args = parser.parse_args(argv)
    if args.cut:
        print_cuts()
        return 0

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
            f"{c.name}: rules {row['checker']} ({row['checker_reason']}); goal hidden by"
            f" {row['goal_hidden_by']}; expect earlier frames alone {row['expect_earlier_frames']};"
            f" sha256 {str(row['sha256'])[:12]} {row.get('code', '')}"
        )
    MANIFEST.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"manifest: {MANIFEST}")
    play = play_command(rows)
    if play:
        print(f"play:  {play}")
        print("judge: uv run python -m scripts.probe_hidden_miss --judge")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
