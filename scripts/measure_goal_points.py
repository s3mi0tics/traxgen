"""Where a goal is, per goal kind and rotation, measured from frames on disk (s57-t1).

Path: traxgen/scripts/measure_goal_points.py

    uv run python -m scripts.measure_goal_points [--rows]

s56-t1 found that one screen point per cell cannot separate two spiral finishes
(`AE9JFGXT6M`, `FJ3Q3YSONC`, 33.3-33.8 px from their goal rail) from a turned-rail
miss (`I4BA3N5V6Y`, 33.7 px), and guessed the cause: a goal rail is drawn in a
different place at each rotation (s55-t62). This measures, under s55-t54's
piece-centre map (`score_trail_maps.PIECE_CENTRE`):

  - **trail-end points**: where finished trails end, per (kind, rotation), as the
    median offset from the cell's piece-centre point. Only ends within `FIT_PX` of
    that point, in runs labelled finished, are fitted; farther ends there are pad
    trails handed to a drop piece or a CATCH, not goal ends.
  - **drawn points**: where the goal piece itself is drawn, from frame pairs with
    and without the goals (the curve ring board `TKLKNFJGT3` against its goal-less
    twin `5H5NQ7HT7D`, and s55-t54/t66's basin and rail calibration squares). Each
    changed pixel goes to the nearest goal cell within `DRAWN_SPLIT_PX`, because a
    ring's five rails touch and do not split into clumps of their own.

Then it scores the reader's separation with each set of points: every labelled
run's critical distance (below), with each run's own ends left out of the fit it
is scored against (leave-one-run-out), so nothing is scored on a point it helped
fit. A radius separates finishes from misses when the widest finished run sits
inside it and the nearest missed run outside; the gap between those two is the
margin.

A run's critical distance: for a finished run, the farthest of its judged ends
from its goal point (every end must be in a goal). For a missed run, the farthest
of its ends; or none when one of its ends reaches a goal rail against its catching
direction, since the reader then answers unread or not finished at any radius.
Ends handed to a drop piece (`trail.HANDOFF_PX` of its column) are not judged.

Offline: frames and course files on disk, no device.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from scripts.score_trail_maps import PIECE_CENTRE, RING_CENTROID, ReaderMap, Run, labelled_runs
from scripts.score_trail_maps import use_map as _use_map
from traxgen.graph import goal_rotation_for, placed_tiles
from traxgen.parser import parse_course

Key = tuple[str, int]  # (goal kind name, rotation)
Offset = tuple[float, float]

# Finished ends farther than this from their cell's point are not goal ends: the
# widest finished end under the piece-centre map is 33.8 px (s56-t1), and handed-on
# pad ends sit 90 px and more away (s57-t1).
FIT_PX = 60.0
# A drawn pixel belongs to the nearest goal cell within this: half a cell step on
# screen is about 31 px, and a rail reaches past it.
DRAWN_SPLIT_PX = 45.0
MIN_DRAWN_PIXELS = 10

FRAMES = Path("screenshots/finish_frames")
RING_MANIFEST = Path("screenshots/ring_board/CURVE.json")
BOARD_SCREEN = Path("screenshots/board_screen")
# (name, with goals, without goals): each drawn source as a frame pair.
DRAWN_PAIRS = (
    ("ring", "TKLKNFJGT3", "5H5NQ7HT7D"),
    ("square", "HMM9NEIAUX", "DSDW3PMRCZ"),
    ("square-rail", "HFRH9AY2HU", "GXY4WJCA7D"),
)


@dataclass(frozen=True)
class GoalEnd:
    """One trail end and the goal nearest it, as an offset from the point the reader
    measures that goal from (`TrailLayout.goal_point`: a basin where it is drawn)."""

    run: str
    label: bool  # the run's label: True, finished
    key: Key
    offset: Offset
    against: bool  # it reaches a goal rail whose catching direction its heading is not
    handed: bool  # it ends in a drop piece's column: handed on, not judged


def point_distance(end: GoalEnd, points: Mapping[Key, Offset]) -> float | None:
    """The end's distance from its goal point; None when its (kind, rotation) has none."""
    p = points.get(end.key)
    if p is None:
        return None
    return math.dist(end.offset, p)


def fit_points(ends: Iterable[GoalEnd], leave_out: str | None = None) -> dict[Key, Offset]:
    """The median finished-end offset per (kind, rotation), without run `leave_out`."""
    acc: dict[Key, list[Offset]] = defaultdict(list)
    for e in ends:
        if e.run == leave_out or not e.label or e.handed or math.hypot(*e.offset) > FIT_PX:
            continue
        acc[e.key].append(e.offset)
    return {
        k: (statistics.median(o[0] for o in v), statistics.median(o[1] for o in v))
        for k, v in acc.items()
    }


def critical(ends: Sequence[GoalEnd], points: Mapping[Key, Offset]) -> float | None:
    """The run's critical distance (module docstring); None when no radius can make it wrong.

    An end whose (kind, rotation) has no point counts as infinitely far: the reader
    would have nothing to put it in.
    """
    judged = [e for e in ends if not e.handed]
    if not judged:
        return None
    if not judged[0].label and any(e.against for e in judged):
        return None
    dists = [point_distance(e, points) for e in judged]
    return max(math.inf if d is None else d for d in dists)


@dataclass(frozen=True)
class Margin:
    finished_max: float
    finished_worst: str
    missed_min: float
    missed_nearest: str

    @property
    def gap(self) -> float:
        return self.missed_min - self.finished_max


def margin(
    by_run: Mapping[str, Sequence[GoalEnd]],
    points: Mapping[Key, Offset] | None = None,
    *,
    leave_one_out: bool = True,
) -> Margin:
    """The widest finished run and the nearest missed run, each scored against points
    fitted without it (or against `points`, fixed, when given)."""
    every = [e for ends in by_run.values() for e in ends]
    fin: list[tuple[float, str]] = []
    miss: list[tuple[float, str]] = []
    for run, ends in by_run.items():
        if not ends:
            continue
        if points is not None:
            pts: Mapping[Key, Offset] = points
        else:
            pts = fit_points(every, run if leave_one_out else None)
        d = critical(ends, pts)
        if d is None:
            continue
        (fin if ends[0].label else miss).append((d, run))
    f = max(fin, default=(math.nan, "-"))
    m = min(miss, default=(math.nan, "-"))
    return Margin(f[0], f[1], m[0], m[1])


def zero_points(by_run: Mapping[str, Sequence[GoalEnd]]) -> dict[Key, Offset]:
    """One point per cell: every (kind, rotation) at the cell's own point."""
    return {e.key: (0.0, 0.0) for ends in by_run.values() for e in ends}


def collect(runs: Iterable[Run], m: ReaderMap = PIECE_CENTRE) -> dict[str, list[GoalEnd]]:
    """Every readable run's trail ends, read under map `m`, which is in force only while
    this reads (`use_map`). The reader's in-goal cut plays no part: an end is kept with
    its offset whatever its distance."""
    out: dict[str, list[GoalEnd]] = {}
    with _use_map(m) as trail:
        for run in runs:
            course = parse_course(run.course.read_bytes())
            try:
                layout = trail.trail_layout(course)
            except trail.TrailUnreadableError:
                continue
            kinds = {
                (t.world_pos.y, t.world_pos.x): (t.kind.name, t.hex_rotation)
                for t in placed_tiles(course)
                if t.kind in trail.GOALS
            }
            catch = dict(layout.catches)
            columns = [trail.drop_column(c, h) for c, h in layout.drops]
            reading = trail.judge_trail(run.before.read_bytes(), run.last.read_bytes(), layout)
            name = f"{run.source} {run.name}"
            while name in out:
                name += "'"
            ends = []
            for e in reading.ends:
                if e.end is None or e.goal is None:
                    continue
                gx, gy = layout.goal_point(e.goal)
                ends.append(
                    GoalEnd(
                        name,
                        run.label,
                        kinds[e.goal],
                        (e.end[0] - gx, e.end[1] - gy),
                        e.goal in catch and e.heading != catch[e.goal],
                        any(trail._segment_px(e.end, a, b) <= trail.HANDOFF_PX for a, b in columns),
                    )
                )
            out[name] = ends
    return out


def drawn_offsets(m: ReaderMap = PIECE_CENTRE) -> list[tuple[str, Key, tuple[int, int], Offset]]:
    """(source, key, cell, offset) for each goal piece drawn in a frame pair on disk."""
    from scripts.read_ring_board import goal_pixels, to_full

    (a, b, c), (d, e, f) = m.affine

    def at(cell: tuple[int, int]) -> Offset:
        return (a * cell[0] + b * cell[1] + c, d * cell[0] + e * cell[1] + f)

    out = []
    for source, with_goals, without in DRAWN_PAIRS:
        if source == "ring":
            if not RING_MANIFEST.exists():
                continue
            cells: dict[tuple[int, int], Key] = {
                tuple(cell): ("GOAL_RAIL", goal_rotation_for(int(side)))  # type: ignore[misc]
                for ring in json.loads(RING_MANIFEST.read_text())["rings"]
                for side, cell in ring["goals"].items()
            }
        else:
            manifest = BOARD_SCREEN / f"{source}.json"
            if not manifest.exists():
                continue
            spec = json.loads(manifest.read_text())
            key = (spec.get("goal_kind", "GOAL_BASIN"), spec.get("goal_rotation", 0))
            cells = {tuple(cell): key for cell in spec["cells"]}  # type: ignore[misc]
        pair = FRAMES / with_goals / "before.png", FRAMES / without / "before.png"
        if not all(p.exists() for p in pair):
            continue
        acc: dict[tuple[int, int], list[Offset]] = defaultdict(list)
        points = {cell: at(cell) for cell in cells}
        for px in goal_pixels(*pair):
            q = to_full(px)
            cell, dist = min(((k, math.dist(q, p)) for k, p in points.items()), key=lambda t: t[1])
            if dist <= DRAWN_SPLIT_PX:
                acc[cell].append(q)
        for cell, pts in sorted(acc.items()):
            if len(pts) < MIN_DRAWN_PIXELS:
                continue
            cx, cy = points[cell]
            off = (statistics.mean(p[0] for p in pts) - cx, statistics.mean(p[1] for p in pts) - cy)
            out.append((source, cells[cell], cell, off))
    return out


def _fmt(o: Offset | None) -> str:
    return "-" if o is None else f"({o[0]:+.1f}, {o[1]:+.1f})"


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rows", action="store_true", help="print every goal end")
    args = ap.parse_args(argv)
    runs = list(labelled_runs())
    by_run = collect(runs)
    every = [e for ends in by_run.values() for e in ends]
    points = fit_points(every)
    drawn: dict[Key, list[Offset]] = defaultdict(list)
    for _source, key, _cell, off in drawn_offsets():
        drawn[key].append(off)

    print(f"{len(by_run)} readable labelled runs of {len(runs)}; {len(every)} ends at a goal")
    print("kind        rot  finished ends  trail-end point     spread   drawn point (n)")
    keys = sorted({e.key for e in every} | set(drawn))
    for k in keys:
        fitted = [
            e
            for e in every
            if e.key == k and e.label and not e.handed and math.hypot(*e.offset) <= FIT_PX
        ]
        p = points.get(k)
        spread = max((math.dist(e.offset, p) for e in fitted), default=None) if p else None
        dp = drawn.get(k)
        dmean = (
            (statistics.mean(o[0] for o in dp), statistics.mean(o[1] for o in dp)) if dp else None
        )
        print(
            f"{k[0]:11} {k[1]:3}  {len(fitted):13}  {_fmt(p):18}  "
            f"{'-' if spread is None else f'{spread:5.1f}':>6}   {_fmt(dmean)} ({len(dp or [])})"
        )
    if args.rows:
        for e in every:
            print(
                f"  {e.run:34} {'fin ' if e.label else 'miss'} {e.key[0]:10} r{e.key[1]}"
                f" {_fmt(e.offset)} |{math.hypot(*e.offset):5.1f}|"
                f"{' against' if e.against else ''}{' handed' if e.handed else ''}"
            )
    print()
    print("separation (critical distance per run; gap = nearest miss - widest finish):")
    old = collect(runs, RING_CENTROID)
    for label, mg in (
        ("ring centroid, one point per cell", margin(old, zero_points(old))),
        ("piece centre, one point per cell", margin(by_run, zero_points(by_run))),
        ("piece centre + point per (kind, rotation), leave-one-run-out", margin(by_run)),
        ("piece centre + point per (kind, rotation), fitted on all", margin(by_run, points)),
    ):
        print(
            f"  {label}:\n    widest finish {mg.finished_max:.1f} ({mg.finished_worst}),"
            f" nearest miss {mg.missed_min:.1f} ({mg.missed_nearest}), gap {mg.gap:+.1f}"
        )
    print()
    print("the three ends s56-t1 could not separate, leave-one-run-out:")
    for run, ends in by_run.items():
        if any(code in run for code in ("AE9JFGXT6M", "FJ3Q3YSONC", "I4BA3N5V6Y")):
            pts = fit_points(every, run)
            ds = [point_distance(e, pts) for e in ends if not e.handed]
            print(
                f"  {run:34} {'fin ' if ends[0].label else 'miss'} "
                + ", ".join("-" if d is None else f"{d:.1f}" for d in ds)
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
