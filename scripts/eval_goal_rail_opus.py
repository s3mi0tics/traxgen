"""Offline check of a direction-aware goal-rail rule against labelled runs (s54-t7, runner "opus").

Path: traxgen/scripts/eval_goal_rail_opus.py

The problem (s54-t6): `trail.read` calls a pad finished when its trail ends within
IN_GOAL_PX of a goal cell's screen centre. `NEJM79WSO7`'s marble stops against
the side of a goal rail turned one rotation off the catching one, 11 px from the
centre, and never climbs it; real finishes end 3-44 px from it. Distance alone
cannot tell them apart.

The rule tried here, RAIL-AXIS PROJECTION: a goal rail at rotation g catches a
marble travelling in world direction d where `graph.goal_rotation_for(d) == g`,
and the marble climbs it in that direction. So the rail's axis on screen runs
from the cell's centre toward `cell.neighbor(d)` (`ring_board.screen_position`
of both). A trail end is ON the rail when it is

- within BAND_PX of that axis, perpendicular to it, and
- between the rail's entrance edge (half a cell back along the axis, plus
  ENTRANCE_SLACK_PX) and its far edge (half a cell forward).

One correction the geometry forces: `screen_position` maps the plate, and a goal
rail is drawn above the plate, so its axis on screen is shifted by a fixed screen
offset RAIL_LIFT. Without it every finish on a rail climbing screen-up (d = 0)
sits 15-26 px (14.6-26.1) to the side of the axis and the turned rail's end sits on it.
RAIL_LIFT is fitted here, on finishes only, as `end - centre = RAIL_LIFT +
f * step(d)` by least squares over every GOAL_RAIL end of a pad labelled
finished that the current reader already puts within IN_GOAL_PX of its goal,
with one pass that drops ends more than 3x the median residual. No miss is in
the fit. A leave-one-code-out refit is printed beside it, so a finish's verdict
does not rest on a lift fitted to itself.

GOAL_BASIN goals keep today's rule (distance <= IN_GOAL_PX). Trail ends come
from `trail.read`, unchanged; only the in-goal decision for GOAL_RAIL differs.
A pad is finished when every trail end it claims is in a goal, as `judge_trail`
has it; a pad with no trail end is unreadable.

    uv run python -m scripts.eval_goal_rail_opus <dataset.json> [--root DIR]

`dataset.json` is s54-t7's labelled set; relative paths in it resolve against
`--root` (default: this checkout).
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from traxgen.graph import goal_rotation_for, placed_tiles
from traxgen.hex import HexVector
from traxgen.parser import parse_course
from traxgen.ring_board import screen_position
from traxgen.trail import IN_GOAL_PX, TrailEnd, read, trail_layout
from traxgen.types import TileKind

# Half the goal rail's width on screen: the ladder is about 22 px across in the
# full 2400x1080 frame, read by eye on 95LZ9N3ISO/before.png (a finish), where
# rail (-3,1) runs screen-up. Finishes measured here sit within 8.4 px of the axis.
BAND_PX = 11.0
# How far before the rail's entrance edge an end may sit and still be on it.
# Zero: the rail starts at its entrance edge. Not fitted.
ENTRANCE_SLACK_PX = 0.0
# Ends dropped from the lift fit when their residual exceeds this multiple of
# the median residual (one pass).
OUTLIER_FACTOR = 3.0

# The travel direction each goal-rail rotation catches, inverted from the
# goal-side rule rather than restated.
CATCHING_TRAVEL: dict[int, int] = {goal_rotation_for(d): d for d in range(6)}

Vec = tuple[float, float]


@dataclass(frozen=True)
class Goal:
    kind: TileKind
    rotation: int


@dataclass(frozen=True)
class End:
    """One trail end, with what the rule needs to judge it."""

    code: str
    run: str
    pad: tuple[int, int]
    truth: str | None  # finished, missed, or None for a pad that loaded no marble
    trail: TrailEnd
    goal: Goal | None


@dataclass(frozen=True)
class Axis:
    """The end in the rail's frame: `along` from the lifted centre toward the
    catching exit, `across` perpendicular to it, `step` one cell along it, all px."""

    travel: int
    along: float
    across: float
    step: float


def rail_step(cell: tuple[int, int], rotation: int) -> tuple[Vec, Vec]:
    """The rail cell's screen centre, and one cell's step along its climb."""
    c = HexVector(y=cell[0], x=cell[1])
    cx, cy = screen_position(c)
    nx, ny = screen_position(c.neighbor(CATCHING_TRAVEL[rotation]))
    return (cx, cy), (nx - cx, ny - cy)


def axis_of(end: End, lift: Vec) -> Axis:
    assert end.trail.end is not None and end.trail.goal is not None and end.goal is not None
    (cx, cy), (sx, sy) = rail_step(end.trail.goal, end.goal.rotation)
    step = math.hypot(sx, sy)
    ux, uy = sx / step, sy / step
    vx, vy = end.trail.end[0] - cx - lift[0], end.trail.end[1] - cy - lift[1]
    return Axis(CATCHING_TRAVEL[end.goal.rotation], vx * ux + vy * uy, -vx * uy + vy * ux, step)


def on_rail(a: Axis, band: float = BAND_PX, slack: float = ENTRANCE_SLACK_PX) -> bool:
    return abs(a.across) <= band and -a.step / 2 - slack <= a.along <= a.step / 2


def end_in_goal(
    end: End, lift: Vec, band: float = BAND_PX, slack: float = ENTRANCE_SLACK_PX
) -> bool:
    if end.goal is not None and end.goal.kind is TileKind.GOAL_RAIL:
        return on_rail(axis_of(end, lift), band, slack)
    return end.trail.in_goal  # GOAL_BASIN: today's rule


def fit_lift(ends: Sequence[End]) -> tuple[Vec, float, int]:
    """Least squares for `end - centre = lift + f * step`; returns lift, f, ends used."""

    def solve(rows: Sequence[End]) -> tuple[float, float, float]:
        # Normal equations for unknowns (lx, ly, f); each end gives an x and a y row.
        m = [[0.0] * 3 for _ in range(3)]
        b = [0.0] * 3
        for e in rows:
            assert e.trail.end is not None and e.trail.goal is not None and e.goal is not None
            (cx, cy), (sx, sy) = rail_step(e.trail.goal, e.goal.rotation)
            for coeffs, rhs in (
                ((1.0, 0.0, sx), e.trail.end[0] - cx),
                ((0.0, 1.0, sy), e.trail.end[1] - cy),
            ):
                for i in range(3):
                    b[i] += coeffs[i] * rhs
                    for j in range(3):
                        m[i][j] += coeffs[i] * coeffs[j]
        return _solve3(m, b)

    def residual(e: End, p: tuple[float, float, float]) -> float:
        assert e.trail.end is not None and e.trail.goal is not None and e.goal is not None
        (cx, cy), (sx, sy) = rail_step(e.trail.goal, e.goal.rotation)
        return math.dist(e.trail.end, (cx + p[0] + p[2] * sx, cy + p[1] + p[2] * sy))

    p = solve(ends)
    cut = OUTLIER_FACTOR * statistics.median(residual(e, p) for e in ends)
    kept = [e for e in ends if residual(e, p) <= cut]
    p = solve(kept)
    return (p[0], p[1]), p[2], len(kept)


def _solve3(m: list[list[float]], b: list[float]) -> tuple[float, float, float]:
    a = [[*row, rhs] for row, rhs in zip(m, b, strict=True)]
    for i in range(3):
        k = max(range(i, 3), key=lambda r: abs(a[r][i]))
        a[i], a[k] = a[k], a[i]
        for r in range(3):
            if r != i:
                f = a[r][i] / a[i][i]
                a[r] = [x - f * y for x, y in zip(a[r], a[i], strict=True)]
    return a[0][3] / a[0][0], a[1][3] / a[1][1], a[2][3] / a[2][2]


def fit_set(ends: Sequence[End]) -> list[End]:
    return [
        e
        for e in ends
        if e.truth == "finished"
        and e.goal is not None
        and e.goal.kind is TileKind.GOAL_RAIL
        and e.trail.in_goal
    ]


def load(dataset: Path, root: Path) -> tuple[list[dict], list[End]]:
    runs = json.loads(dataset.read_text())
    ends: list[End] = []
    for r in runs:

        def p(s: str) -> Path:
            return Path(s) if Path(s).is_absolute() else root / s

        course = parse_course(p(r["course_path"]).read_bytes())
        layout = trail_layout(course)
        goals = {
            (t.world_pos.y, t.world_pos.x): Goal(t.kind, t.hex_rotation)
            for t in placed_tiles(course)
            if t.kind in (TileKind.GOAL_RAIL, TileKind.GOAL_BASIN)
        }
        assert sorted(goals) == sorted(tuple(g["cell"]) for g in r["goals"]), r["code"]
        found = read(
            Image.open(p(r["before"])), Image.open(p(r["last"])), layout.pads, layout.goals
        )
        truth = {tuple(x["pad"]): x["truth"] for x in r["pads"]}
        run = r["frames_dir"].rstrip("/").split("finish_frames/")[-1]
        for t in found:
            pad = tuple(int(v) for v in t.pad.split()[1].split(","))
            ends.append(
                End(r["code"], run, pad, truth.get(pad), t, goals.get(t.goal) if t.goal else None)
            )
        # The current verdict recomputed here must be the one the dataset stored.
        for key, stored in r["current"]["pads"].items():
            pad = tuple(int(v) for v in key.split(","))
            mine = [
                e.trail for e in ends if e.run == run and e.pad == pad and e.trail.end is not None
            ]
            now = None if not mine else all(e.in_goal for e in mine)
            assert now == stored["in_goal"], (run, key, now, stored["in_goal"])
    return runs, ends


def pad_verdict(pad_ends: Sequence[End], judge) -> str:
    seen = [e for e in pad_ends if e.trail.end is not None]
    if not seen:
        return "unreadable"
    return "finished" if all(judge(e) for e in seen) else "missed"


def confusion(rows: Sequence[tuple[str, str]]) -> dict[str, int]:
    c = {"tp": 0, "fn": 0, "fp": 0, "tn": 0, "unreadable": 0}
    for truth, verdict in rows:
        if verdict == "unreadable":
            c["unreadable"] += 1
        elif truth == "finished":
            c["tp" if verdict == "finished" else "fn"] += 1
        else:
            c["fp" if verdict == "finished" else "tn"] += 1
    return c


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dataset", type=Path)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = ap.parse_args()
    runs, ends = load(args.dataset, args.root)

    fitted = fit_set(ends)
    lift, f, used = fit_lift(fitted)
    print(
        f"RAIL_LIFT fitted on {used} of {len(fitted)} finish ends (codes: "
        f"{', '.join(sorted({e.code for e in fitted}))}): "
        f"lift = ({lift[0]:.1f}, {lift[1]:.1f}) px, finishes stop f = {f:.2f} cell past the centre"
    )
    loco = {
        code: fit_lift([e for e in fitted if e.code != code])[0] for code in {e.code for e in ends}
    }

    by_pad: dict[tuple[str, tuple[int, int]], list[End]] = {}
    for e in ends:
        by_pad.setdefault((e.run, e.pad), []).append(e)

    print()
    hdr = (
        f"{'run':18s} {'pad':8s} {'truth':9s} {'current':10s} {'rule':10s} {'loco':10s}"
        "  numbers per end"
    )
    print(hdr)
    print("-" * len(hdr))
    cur_rows, rule_rows, loco_rows = [], [], []
    for r in runs:
        run = r["frames_dir"].rstrip("/").split("finish_frames/")[-1]
        for lab in r["pads"]:
            pad = tuple(lab["pad"])
            pe = by_pad.get((run, pad), [])
            cur = pad_verdict(pe, lambda e: e.trail.in_goal)
            rule = pad_verdict(pe, lambda e: end_in_goal(e, lift))
            lo = pad_verdict(pe, lambda e, c=r["code"]: end_in_goal(e, loco[c]))
            cur_rows.append((lab["truth"], cur))
            rule_rows.append((lab["truth"], rule))
            loco_rows.append((lab["truth"], lo))
            nums = []
            for e in pe:
                if e.trail.end is None:
                    nums.append("no trail")
                elif e.goal is not None and e.goal.kind is TileKind.GOAL_RAIL:
                    a = axis_of(e, lift)
                    nums.append(
                        f"rail{list(e.trail.goal)} r{e.goal.rotation} d{a.travel} "
                        f"dist {e.trail.distance_px} along {a.along:+.1f}/{a.step:.0f} "
                        f"({a.along / a.step:+.2f}) across {a.across:+.1f}"
                    )
                else:
                    kind = e.goal.kind.name if e.goal else "none"
                    nums.append(
                        f"{kind}{list(e.trail.goal) if e.trail.goal else ''} "
                        f"dist {e.trail.distance_px}"
                    )
            print(
                f"{run:18s} {list(pad)!s:8s} {lab['truth']:9s} {cur:10s} {rule:10s} {lo:10s}  "
                + " | ".join(nums)
            )

    print()
    print(
        f"bounds: |across| <= {BAND_PX} px; entrance edge - {ENTRANCE_SLACK_PX} px "
        f"<= along <= far edge (+/- half a cell step); GOAL_BASIN: dist <= {IN_GOAL_PX} px"
    )
    print("confusion, finished = positive (labelled pads only):")
    for name, rows in (
        ("current", cur_rows),
        ("rule", rule_rows),
        ("rule, leave-one-code-out lift", loco_rows),
    ):
        print(f"  {name:30s} {confusion(rows)}")

    print()
    print("sensitivity of the rule (fitted lift) to its two set constants:")
    for slack in (0.0, 16.0, 17.0):
        line = []
        for band in (6.0, 8.0, 10.0, 11.0, 14.0, 17.0, 20.0, 21.0, 26.0):
            rows = []
            for r in runs:
                run = r["frames_dir"].rstrip("/").split("finish_frames/")[-1]
                for lab in r["pads"]:
                    pe = by_pad.get((run, tuple(lab["pad"])), [])
                    rows.append(
                        (
                            lab["truth"],
                            pad_verdict(pe, lambda e, b=band, s=slack: end_in_goal(e, lift, b, s)),
                        )
                    )
            c = confusion(rows)
            line.append(f"band {band:g}: tp{c['tp']} fn{c['fn']} fp{c['fp']} tn{c['tn']}")
        print(f"  slack {slack:g} px  " + "; ".join(line))


if __name__ == "__main__":
    main()
