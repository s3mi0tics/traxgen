"""Prototype: a goal rail finishes only when the trail arrives by its catching side (s54-t7).

Path: traxgen/scripts/eval_goal_rail_fable.py

    uv run python -m scripts.eval_goal_rail_fable <dataset.json>

The s54-t6 false finish: `NEJM79WSO7`'s goal rail is turned away from the
marble, which stops against the rail's foot inside the goal cell, 11 px from
its centre, closer than real finishes (26-44 px, up the rail). Distance alone
cannot tell them apart. This script keeps `trail.read`'s trail-end extraction
exactly and changes only the in-goal decision for GOAL_RAIL goals (GOAL_BASIN
keeps the distance rule), judging each labelled pad three ways:

RULE (ENTRY: the direction of the trail's final stretch). A goal rail at
rotation r catches a marble travelling in world direction d = (r + 5) % 6, the
inverse of `graph.goal_rotation_for`. Its screen direction is one step of d
through `ring_board.screen_position`. The trail's final stretch is the vector
from the mean of its pixels within STRETCH_PX of the end to the end; it is
classified to the nearest of the six world directions on screen, and the end
is a finish when that direction is d (and the end is in the goal, as today).
Nearest-of-six rather than a cosine cut because the six directions are not 60
degrees apart on screen: NE and NW are 37 degrees apart (cos 0.80), E and SE
81 (cos 0.16), so no one cosine threshold is principled; the miss's stretch
has cos +0.09 against E and classifies as SE. STRETCH_PX is one cell's short
step on screen (62 px, derived from the screen map, not fitted): the stretch
is then the rail's own length and the step into the cell, which is always
along d for a caught marble. The sensitivity line under the table shows the
classification at 45, 62 and 90 px: every finish classifies the same at all
three, the miss never classifies as d at any.

Known failure, inherited from the extraction: `95LZ9N3ISO` pad (-5,2)'s "end"
(the trail pixel farthest from the pad) is on the curve below the rail, not
on the rail, because the trail doubles back; its final stretch then reads the
curve. The rule says missed there (a false miss, never a false finish).

CROSSING (the kickoff's first wording, kept for comparison). Every trail
pixel is assigned to its hex cell by inverting the screen map; the sides by
which the trail crosses into the goal cell are the neighbours whose trail
pixels touch the goal cell's. A finish needs the entrance side (d + 3) % 6
among them. It reads the miss and the doubled-back trail right, but it is
loose: a rail's climb draws its top higher on screen, which lands those pixels
in the E neighbour (the recurring extra side 0), so the test has to be "among"
rather than "exactly", and a wrong-side arrival that straddles two cells (the
miss crosses by sides 1 and 2) would pass it for a rail whose entrance is
either. It also finds no crossing where the trail is hidden under a piece at
the cell edge (4 finishes). Not the rule.

ROUTE (geometry, no pixels). The checker's walk from this pad with the other
pads removed (`track_graph._Walk`): VALID means every route from this pad ends
caught by a goal, which for a goal rail means it arrived by the catching side.
INVALID names the dead end; UNMEASURED when the course has pieces the checker
does not model (rails, pillars). The column combines it with today's distance
rule: a pad whose route is INVALID cannot have finished. It is the cheap gate
to put in front of any pixel reading, and it says nothing about the run
itself, so it cannot replace one.

Nothing is fitted on NEJM79WSO7 or WLTPUBTGFJ: STRETCH_PX comes from the
screen map, and the nearest-of-six classification has no threshold. The
choice of ENTRY over CROSSING was made on the finishes (CROSSING misses 5 of
them, ENTRY 2) and on the straddling argument above.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from traxgen import track_graph
from traxgen.graph import PlacedTile, course_plate_positions, placed_tiles
from traxgen.hex import DIRECTION_NAMES, HEX_DIRECTIONS, HexVector
from traxgen.parser import parse_course
from traxgen.ring_board import STANDARD_SQUARE_SCREEN, screen_position
from traxgen.trail import (
    Cell,
    Pixel,
    TrailEnd,
    TrailUnreadableError,
    pieces,
    read,
    trail_layout,
    trail_mask,
)
from traxgen.types import TileKind

REPO = Path(__file__).resolve().parent.parent
FRAMES_ROOT = Path("/Users/colbykauk/Claude/Projects/traxgen")

_ORIGIN = screen_position(HexVector(0, 0))
_STEP_PX = tuple(
    (screen_position(HexVector(*HEX_DIRECTIONS[d]))[0] - _ORIGIN[0],
     screen_position(HexVector(*HEX_DIRECTIONS[d]))[1] - _ORIGIN[1])
    for d in range(6)
)
# One cell's shortest step on screen: 62.5 px (world E/W). The neighbourhood
# disc of a cell, the final stretch, and the crossing ring are all sized by it.
CELL_PX = min(math.hypot(*v) for v in _STEP_PX)
STRETCH_PX = CELL_PX
SENSITIVITY_PX = (45.0, 62.0, 90.0)
VERDICT_KEYS = ("current", "rule", "crossing", "route")


def screen_unit(direction: int) -> tuple[float, float]:
    """Unit screen vector of one step in world `direction`."""
    vx, vy = _STEP_PX[direction]
    n = math.hypot(vx, vy)
    return (vx / n, vy / n)


def cosine(v: tuple[float, float], direction: int) -> float:
    n = math.hypot(*v)
    if n == 0:
        return float("nan")
    ux, uy = screen_unit(direction)
    return (v[0] * ux + v[1] * uy) / n


def nearest_direction(v: tuple[float, float]) -> int | None:
    """Which of the six world directions `v` points along on screen; None for a zero vector."""
    if math.hypot(*v) == 0:
        return None
    return max(range(6), key=lambda d: cosine(v, d))


def catching_direction(rail_rotation: int) -> int:
    """The travel direction a goal rail at `rail_rotation` catches: goal_rotation_for inverted."""
    return (rail_rotation + 5) % 6


@dataclass(frozen=True)
class EndJudgement:
    end: TrailEnd
    goal_kind: TileKind
    rail_rotation: int | None
    catch: int | None  # catching travel direction
    stretch_dir: int | None  # ENTRY: nearest direction of the final stretch
    stretch_cos: float  # cosine of the final stretch against the catching direction
    stretch_by_radius: tuple[int | None, ...]  # ENTRY classification at 45, 62, 90 px
    crossing_dirs: tuple[int, ...]  # CROSSING: sides the trail crosses the cell's edge by

    @property
    def entry_finish(self) -> bool:
        if self.goal_kind is not TileKind.GOAL_RAIL:
            return self.end.in_goal
        return self.end.in_goal and self.stretch_dir == self.catch

    @property
    def entrance(self) -> int | None:
        """The side a caught marble enters the goal cell by: it faces where it came from."""
        return None if self.catch is None else (self.catch + 3) % 6

    @property
    def crossing_finish(self) -> bool | None:
        """None when the trail never crosses into the goal cell from a neighbour."""
        if self.goal_kind is not TileKind.GOAL_RAIL:
            return self.end.in_goal
        if not self.crossing_dirs:
            return None
        return self.end.in_goal and self.entrance in self.crossing_dirs



def final_stretch(piece: Sequence[Pixel], end: Pixel, radius: float) -> tuple[float, float]:
    near = [q for q in piece if math.dist(q, end) <= radius]
    mx = sum(q[0] for q in near) / len(near)
    my = sum(q[1] for q in near) / len(near)
    return (end[0] - mx, end[1] - my)


def cell_of(pixel: Pixel) -> Cell:
    """The standard-square cell drawn at `pixel`: the screen map inverted, then hex-rounded.

    Ground level only. A pixel up a rail is drawn higher on screen than the
    ground beneath it, so it may land in a neighbouring cell here.
    """
    (a, b, c), (d, e, f) = STANDARD_SQUARE_SCREEN
    det = a * e - b * d
    u, v = pixel[0] - c, pixel[1] - f
    y = (e * u - b * v) / det
    x = (-d * u + a * v) / det
    # Cube rounding (Red Blob Games): q = x, r = y, s = -q - r.
    q, r, s = x, y, -x - y
    rq, rr, rs = round(q), round(r), round(s)
    dq, dr, ds = abs(rq - q), abs(rr - r), abs(rs - s)
    if dq > dr and dq > ds:
        rq = -rr - rs
    elif dr > ds:
        rr = -rq - rs
    return (rr, rq)


def crossings(piece: Sequence[Pixel], goal: Cell) -> tuple[int, ...]:
    """The sides by which the trail crosses into the goal cell, sorted.

    Every trail pixel is assigned to a cell; a neighbouring cell whose trail
    pixels touch (8-connected) the goal cell's trail pixels is a crossing, and
    the side is the direction from the goal cell to that neighbour.
    """
    by_cell: dict[Cell, set[Pixel]] = {}
    for q in piece:
        by_cell.setdefault(cell_of(q), set()).add(q)
    inside = by_cell.get(goal, set())
    goal_hex = HexVector(*goal)
    sides: list[int] = []
    for side in range(6):
        n = goal_hex.neighbor(side)
        outside = by_cell.get((n.y, n.x), set())
        if any(
            (p[0] + dx, p[1] + dy) in inside
            for p in outside
            for dx in (-1, 0, 1)
            for dy in (-1, 0, 1)
        ):
            sides.append(side)
    return tuple(sides)


def judge_end(end: TrailEnd, piece: Sequence[Pixel], goal: PlacedTile) -> EndJudgement:
    assert end.end is not None and end.goal is not None
    if goal.kind is not TileKind.GOAL_RAIL:
        return EndJudgement(end, goal.kind, None, None, None, float("nan"), (), ())
    catch = catching_direction(goal.hex_rotation)
    v = final_stretch(piece, end.end, STRETCH_PX)
    by_radius = tuple(
        nearest_direction(final_stretch(piece, end.end, r)) for r in SENSITIVITY_PX
    )
    return EndJudgement(
        end, goal.kind, goal.hex_rotation, catch, nearest_direction(v), cosine(v, catch),
        by_radius, crossings(piece, end.goal),
    )


def route_arrives(course, pad_cell: Cell) -> str:
    """ROUTE: the checker's verdict for this pad alone: valid, invalid:<why>, unmeasured:<why>."""
    why = track_graph._unmodelled(course)
    if why is not None:
        return f"unmeasured:{why}"
    tiles = list(placed_tiles(course))
    by_cell: dict[Cell, PlacedTile] = {}
    starter = None
    for t in tiles:
        key = (t.world_pos.y, t.world_pos.x)
        if t.kind is TileKind.STARTER:
            if key != pad_cell:
                continue
            starter = t
        if key in by_cell:
            return f"unmeasured:cell {key} holds more than one tile"
        by_cell[key] = t
    if starter is None:
        return "unmeasured:no starter on this pad"
    walk = track_graph._Walk(
        by_cell, track_graph.PIECE_RULES,
        track_graph.Board(frozenset(course_plate_positions(course))),
    )
    verdict = walk.launch(starter)
    if verdict.status is track_graph.TrackStatus.VALID:
        return "valid"
    return f"{verdict.status.value}:{verdict.reason}"


def verdict_word(finished: bool | None) -> str:
    return "unreadable" if finished is None else ("finished" if finished else "missed")


def pad_verdict(judgements: Sequence[EndJudgement], key: str) -> bool | None:
    if not judgements:
        return None
    return all(getattr(j, key) for j in judgements)


def resolve(path: str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else FRAMES_ROOT / p


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    dataset = json.loads(Path(argv[0]).read_text())
    rows: list[tuple[str, ...]] = []
    counts: dict[str, dict[str, int]] = {k: {} for k in VERDICT_KEYS}
    sensitivity: list[str] = []
    for entry in dataset:
        code = entry["code"]
        course = parse_course(resolve(entry["course_path"]).read_bytes())
        goals_by_cell = {
            (t.world_pos.y, t.world_pos.x): t
            for t in placed_tiles(course)
            if t.kind in (TileKind.GOAL_RAIL, TileKind.GOAL_BASIN)
        }
        try:
            layout = trail_layout(course)
        except TrailUnreadableError as exc:
            layout, unreadable_why = None, str(exc)
        if layout is not None:
            before = Image.open(resolve(entry["before"]))
            last = Image.open(resolve(entry["last"]))
            found = pieces(trail_mask(before, last))
            piece_of: dict[Pixel, list[Pixel]] = {q: p for p in found for q in p}
            ends = read(before, last, layout.pads, layout.goals)
        run = Path(entry["last"]).parent.name
        for pad in entry["pads"]:
            cell = tuple(pad["pad"])
            name = f"pad {cell[0]},{cell[1]}"
            truth = pad["truth"]
            route = route_arrives(course, cell)
            if layout is None:
                current = entry_v = crossing_v = None
                numbers = f"unreadable: {unreadable_why}"
                judgements: list[EndJudgement] = []
            else:
                mine = [e for e in ends if e.pad == name and e.end is not None]
                judgements = [
                    judge_end(e, piece_of[e.end], goals_by_cell[e.goal]) for e in mine
                ]
                current = all(j.end.in_goal for j in judgements) if judgements else None
                entry_v = pad_verdict(judgements, "entry_finish")
                crossing_v = pad_verdict(judgements, "crossing_finish")
                numbers = "; ".join(_describe(j) for j in judgements) or "no trail"
                for j in judgements:
                    if j.goal_kind is TileKind.GOAL_RAIL:
                        sensitivity.append(
                            f"  {code} {name} goal {j.end.goal}: catch {j.catch} "
                            f"({DIRECTION_NAMES[j.catch]}); stretch at 45/62/90 px -> "
                            + "/".join("-" if d is None else str(d) for d in j.stretch_by_radius)
                        )
            # ROUTE combined with the pixel end: the distance rule, except that
            # a pad whose route the checker calls INVALID cannot have finished.
            # An unmeasured route leaves the distance rule as it is.
            route_v: bool | None = current
            if current is not None and route.startswith("invalid"):
                route_v = False
            rows.append((
                code, run, name, truth, verdict_word(current), verdict_word(entry_v),
                verdict_word(crossing_v), route, numbers, pad["source"],
            ))
            for key, v in zip(VERDICT_KEYS, (current, entry_v, crossing_v, route_v), strict=True):
                _count(counts[key], truth, v)
    _print(rows, counts, sensitivity)
    return 0


def _describe(j: EndJudgement) -> str:
    e = j.end
    assert e.end is not None
    if j.goal_kind is not TileKind.GOAL_RAIL:
        return f"basin {e.goal} dist {e.distance_px}"
    assert j.catch is not None
    cross = ",".join(str(s) for s in j.crossing_dirs) or "none"
    return (
        f"rail {e.goal} rot{j.rail_rotation} catch {j.catch}({DIRECTION_NAMES[j.catch]}) "
        f"dist {e.distance_px} | stretch -> {_dname(j.stretch_dir)} cos {j.stretch_cos:+.2f} "
        f"| crosses side {cross}, entrance {j.entrance}"
    )


def _dname(d: int | None) -> str:
    return "none" if d is None else f"{d}({DIRECTION_NAMES[d]})"


def _count(bucket: dict[str, int], truth: str, verdict: bool | None) -> None:
    if verdict is None:
        key = "unreadable"
    elif truth == "finished":
        key = "tp" if verdict else "fn"
    else:
        key = "fp" if verdict else "tn"
    bucket[key] = bucket.get(key, 0) + 1


def _print(
    rows: list[tuple[str, ...]], counts: dict[str, dict[str, int]], sensitivity: list[str]
) -> None:
    head = ("code", "run", "pad", "truth", "current", "RULE", "CROSSING", "ROUTE")
    n = len(head)
    widths = [max(len(str(r[i])) for r in (head, *rows)) for i in range(n)]
    print("  ".join(h.ljust(w) for h, w in zip(head, widths, strict=True)) + "  numbers | source")
    for r in rows:
        cells = "  ".join(str(c).ljust(w) for c, w in zip(r[:n], widths, strict=True))
        print(f"{cells}  {r[n]} | {r[n + 1]}")
    print()
    print("RULE: the end is in the goal and the trail's final stretch runs along the catching")
    print("direction (ENTRY). CROSSING and ROUTE are the other two readings, for comparison.")
    print("confusion (finished as positive): tp fn fp tn unreadable")
    for key in VERDICT_KEYS:
        c = counts[key]
        cells = " ".join(f"{k}={c.get(k, 0)}" for k in ("tp", "fn", "fp", "tn", "unreadable"))
        print(f"  {key:9s} {cells}")
    print()
    print("ENTRY sensitivity to STRETCH_PX (nearest direction of the final stretch):")
    print("\n".join(sensitivity))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
