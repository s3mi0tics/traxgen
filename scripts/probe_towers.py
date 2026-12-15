"""A board that pins a stacker tower's height in one play (s58-t61's proposal, s58-t65).

    uv run python -m scripts.probe_towers             # build and write, no upload
    uv run python -m scripts.probe_towers --upload    # also upload the board
    uv run python -m scripts.probe_towers --judge     # read the board's newest run

Path: traxgen/scripts/probe_towers.py

The corpus reads a stacker tower as 14 small stackers tall (`heights.TOWER_SMALL`;
s58-t61: 13 puts 11 rails past their limit, 15 puts 35). No run has pinned it. This
board does, in one play, from Colby's kinds only: STARTER, CURVE, GOAL_BASIN,
stackers, STRAIGHT rails and his two tower kinds.

Each ring is a launch pad on 22 small stackers, a long rail (4 cells) down to a
CURVE on a tower, a long rail down to a CURVE on 6, and a medium rail (3 cells)
down to a GOAL_BASIN on the baseplate. At a tower of 14 both long rails drop 8,
exactly their limit, and the marble finishes. At 13 the first drops 9: it is not
drawn, so the pad has no connection and loads no marble (s55-t19). At 15 the
second drops 9: the marble leaves the tower's curve with no rail and stops there.
Every rule in `probe_rail_limit` (the validator's drop rule and the length rule at
all three of its points) says the same at 13, 14 and 15.

Two tower rings, one closed and one opened, and a control ring whose CURVE stands
on 14 small stackers instead. The control differs from the tower rings in the
tower alone, so a tower ring that fails beside a finished control blames the
tower. A tower ring that fails has two readings each way: no marble is a tower of
13 or less, or a rail end at a tower that the app does not draw; a stop at the
tower is 15 or more, or a curve on a tower that does not carry. A finish rules
out all four.

A rail end at a tower names the tower's retainer at local (0, 0) and meets the
tile on top (the corpus: 1,417 of 1,417 rail ends at a CURVE on one tower; the
validator reads them so since s55-t43). The tower stands at rotation 0 and height
0, its CURVE at height 0 on top, as most corpus towers do. No traxgen course has
held a tower before this one.

The board holds more stackers, pads, basins and rails than Colby's set: it is for
the app, never the table, and is validated against `rail_board.BOARD_SET`. Tests
sit at least `GAP` cells apart, and every raised piece's top is on screen, so the
trail reader gives each pad its own trail. Output: screenshots/towers/.
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import math
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

from scripts.probe_rail_limit import (
    LENGTH_HIGH,
    LENGTH_LOW,
    LENGTH_T21,
    PAD_MOVED,
    by_height,
    flat_rail,
    pad_changed,
    rails_of,
)
from scripts.probe_rails import PLATES, edge, raised, rail_end
from scripts.rail_board import BOARD_SET, GAP, free_cells
from traxgen.android import DEFAULT_SCREENSHOT_DIR, placement_of
from traxgen.domain import (
    Course,
    RailConstructionData,
    RailConstructionExitIdentifier,
    TileTowerConstructionData,
    TileTowerTreeNodeData,
)
from traxgen.heights import TOWER_SMALL
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.layout import build_course, world_placements
from traxgen.ring_board import (
    HIDDEN_MARGIN_PX,
    TOOLBAR_RECTS,
    hex_distance,
    is_buildable,
    under_toolbar,
)
from traxgen.route_search import _steps, basin_rotation
from traxgen.serializer import serialize_course
from traxgen.track_graph import CURVE_TRACKS
from traxgen.trail import IN_GOAL_PX, STRETCH_PX, screen_point
from traxgen.types import RailKind, TileKind

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "towers"
MANIFEST = "board.json"
BOARD = "towers"

PAD = 22  # the launch pad's height, small stackers
LOW = 6  # the second CURVE's height
LONG, MEDIUM = 4, 3  # rail lengths, cells apart
PORT_Y = 0.27  # every rail end here: a ground port (the corpus' every tower end)
FIRST_RETAINER = 1000  # non-base retainers count up from 1000 (#5)
FRAME = (2400, 1080)  # the emulator's screenshot, px
TOWER_HEIGHTS = (13, 14, 15)  # the tower heights the board tells apart

# The rules that say whether a rail is drawn: the validator's and the length rule's
# three points (s58-t21, s58-t47). They agree on every rail here at 13, 14 and 15.
RULES = MappingProxyType({
    "height": by_height, "length": LENGTH_T21, "length_low": LENGTH_LOW,
    "length_high": LENGTH_HIGH,
})

# The three rings, in board order: the tower kind under the first CURVE, or None for
# the control, whose CURVE stands on TOWER_SMALL small stackers.
SUPPORTS: tuple[tuple[str, TileKind | None], ...] = (
    ("closed", TileKind.STACKER_TOWER_CLOSED),
    ("opened", TileKind.STACKER_TOWER_OPENED),
    ("control", None),
)

NO_MARBLE = "no marble"
AT_TOWER = "stops at the tower"
AT_LOW = "stops at the low curve"
FINISHED = "finished"


@dataclass(frozen=True)
class Ring:
    """One test: pad -> CURVE on `support` -> CURVE on LOW -> GOAL_BASIN, by three rails
    travelling `turns` (world directions)."""

    name: str
    support: TileKind | None
    pad: HexVector
    turns: tuple[int, int, int]

    @property
    def tower(self) -> HexVector:
        return _walk(self.pad, self.turns[0], LONG)

    @property
    def low(self) -> HexVector:
        return _walk(self.tower, self.turns[1], LONG)

    @property
    def basin(self) -> HexVector:
        return _walk(self.low, self.turns[2], MEDIUM)

    @property
    def stops(self) -> tuple[HexVector, HexVector, HexVector, HexVector]:
        return (self.pad, self.tower, self.low, self.basin)

    def cells(self) -> list[HexVector]:
        """Every cell the ring uses: its four pieces and the cells under its rails."""
        out = [self.pad]
        for start, travel, length in zip(self.stops[:3], self.turns, (LONG, LONG, MEDIUM),
                                         strict=True):
            out += [_walk(start, travel, i) for i in range(1, length + 1)]
        return out

    def rotations(self) -> tuple[int, int, int, int]:
        """STARTER, the two CURVEs and the basin, each turned to pass the marble on."""
        first, second, third = self.turns
        return (first % 2, _curve_rotation(first, second), _curve_rotation(second, third),
                basin_rotation(third))

    def drops(self, tower: int = TOWER_SMALL) -> tuple[int, int, int]:
        """Each rail's drop when a tower is `tower` small stackers; the control's never move."""
        top = TOWER_SMALL if self.support is None else tower
        return (PAD - top, top - LOW, LOW)


def _walk(cell: HexVector, travel: int, steps: int) -> HexVector:
    for _ in range(steps):
        cell = cell.neighbor(travel)
    return cell


def _curve_rotation(travel: int, leave: int) -> int:
    return next(r for r, out in _steps(CURVE_TRACKS, travel) if out == leave)


# --- what each tower height shows ---------------------------------------------------

def rails_drawn(ring: Ring, tower: int) -> dict[str, tuple[bool, bool, bool]]:
    """Per rule, whether each of the ring's three rails is drawn at a tower of `tower`."""
    lengths = (LONG, LONG, MEDIUM)
    return {
        name: tuple(rule(flat_rail(n, d)) for n, d in zip(lengths, ring.drops(tower),
                                                           strict=True))
        for name, rule in RULES.items()
    }


def outcome(drawn: Sequence[bool]) -> str:
    """What a marble does on a ring whose rails are drawn as `drawn`."""
    match tuple(drawn):
        case (False, _, _):
            return NO_MARBLE
        case (True, False, _):
            return AT_TOWER
        case (True, True, False):
            return AT_LOW
        case _:
            return FINISHED


def reading(ring: Ring, tower: int) -> str:
    """The one outcome every rule predicts at `tower`; ValueError where they disagree."""
    found = {outcome(d) for d in rails_drawn(ring, tower).values()}
    if len(found) != 1:
        raise ValueError(f"{ring.name} at {tower}: the rules disagree, {sorted(found)}")
    return found.pop()


WHERE = MappingProxyType({
    NO_MARBLE: "the pad: its marble stays, no trail",
    AT_TOWER: "a trail ending at the tower, not in the basin",
    AT_LOW: "a trail ending at the low curve, not in the basin",
    FINISHED: "a trail ending in the basin",
})
MEANS = MappingProxyType({
    NO_MARBLE: "a tower of 13 or less, or a rail end at a tower the app does not draw",
    AT_TOWER: "a tower of 15 or more, or a curve on a tower that does not carry",
    FINISHED: "a tower of 14: the rail ends at a tower and the curve on it work too",
})


# --- placing the rings --------------------------------------------------------------

def visible(point: tuple[float, float]) -> bool:
    """On the frame and clear of the toolbar, by the toolbar's own margin."""
    m = HIDDEN_MARGIN_PX
    x, y = point
    inside = m <= x <= FRAME[0] - m and m <= y <= FRAME[1] - m
    return inside and not any(
        left - m <= x <= right + m and top - m <= y <= bottom + m
        for left, top, right, bottom in TOOLBAR_RECTS
    )


def _segment_px(p: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
    vx, vy = b[0] - a[0], b[1] - a[1]
    span = vx * vx + vy * vy
    t = 0.0 if span == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / span))
    return math.dist(p, (a[0] + t * vx, a[1] + t * vy))


def columns(ring: Ring) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    """The screen segment each raised piece's stack covers: ground point to top."""
    out = []
    for cell, height in zip(ring.stops[:3], (PAD, TOWER_SMALL, LOW), strict=True):
        c = (cell.y, cell.x)
        out.append((screen_point(c), screen_point(c, height)))
    return out


def fits(ring: Ring) -> bool:
    """Every cell buildable and off the toolbar, no cell used twice, every piece's top on
    screen."""
    cells = ring.cells()
    if len(set(cells)) != len(cells):
        return False
    if not all(is_buildable(PLATES, c) and not under_toolbar(c) for c in cells):
        return False
    tops = zip(ring.stops, (PAD, TOWER_SMALL, LOW, 0), strict=True)
    return all(visible(screen_point((c.y, c.x), h)) for c, h in tops)


def candidates() -> Iterator[Ring]:
    """Every ring that fits, unnamed, by pad (y, x), then first direction, then the turns."""
    for pad in free_cells():
        for first in range(6):
            for _, second in _steps(CURVE_TRACKS, first):
                for _, third in _steps(CURVE_TRACKS, second):
                    ring = Ring("", None, pad, (first, second, third))
                    if fits(ring):
                        yield ring


def apart(ring: Ring, others: Sequence[Ring]) -> bool:
    """At least GAP cells from every other ring, and no basin drawn within one cell step of
    any raised stack (the trail there would be hidden behind it)."""
    if any(hex_distance(a, b) < GAP for o in others for a in ring.cells() for b in o.cells()):
        return False
    rings = [*others, ring]
    for r in rings:
        basin = screen_point((r.basin.y, r.basin.x))
        if any(_segment_px(basin, a, b) < STRETCH_PX for o in rings for a, b in columns(o)):
            return False
    return True


def place() -> tuple[Ring, ...]:
    """The rings of SUPPORTS, in order, from the first candidates that keep apart: a
    depth-first search, since the first ring that fits alone can leave no room."""
    pool = list(candidates())

    def extend(placed: tuple[Ring, ...]) -> tuple[Ring, ...] | None:
        if len(placed) == len(SUPPORTS):
            return placed
        name, support = SUPPORTS[len(placed)]
        for ring in pool:
            ring = dataclasses.replace(ring, name=name, support=support)
            if apart(ring, placed):
                found = extend((*placed, ring))
                if found is not None:
                    return found
        return None

    found = extend(())
    if found is None:
        raise LookupError(f"no room for {len(SUPPORTS)} rings")
    return found


# --- building the board -------------------------------------------------------------

def build(rings: Sequence[Ring]) -> Course:
    """The rings on the standard square: each tower ring's first CURVE on its tower, whose
    rail ends name the tower's retainer at (0, 0)."""
    tiles, heights = [], {}
    for ring in rings:
        kinds = (TileKind.STARTER, TileKind.CURVE, TileKind.CURVE, TileKind.GOAL_BASIN)
        tiles += list(zip(kinds, ring.stops, ring.rotations(), strict=True))
        heights[ring.pad] = PAD
        heights[ring.low] = LOW
        if ring.support is None:
            heights[ring.tower] = TOWER_SMALL
    course = raised(build_course(plate_world_positions=PLATES,
                                 tiles=world_placements(PLATES, tiles), title=f"traxgen-{BOARD}"),
                    heights)
    towers = [r for r in rings if r.support is not None]
    retainers = {r.tower: FIRST_RETAINER + i for i, r in enumerate(towers)}
    kinds = {r.tower: r.support for r in towers}
    layers = []
    for layer in course.layer_construction_data:
        cells = []
        for cell in layer.cell_construction_datas:
            world = layer.world_hex_position + cell.local_hex_position
            if world in retainers:
                tower = TileTowerConstructionData(
                    kind=kinds[world], height_in_small_stacker=0, hex_rotation=0,
                    retainer_id=retainers[world])
                cell = dataclasses.replace(cell, tree_node_data=TileTowerTreeNodeData(
                    0, tower, (cell.tree_node_data,)))
            cells.append(cell)
        layers.append(dataclasses.replace(layer, cell_construction_datas=tuple(cells)))
    course = dataclasses.replace(course, layer_construction_data=tuple(layers))

    def end(cell: HexVector, world_dir: int) -> RailConstructionExitIdentifier:
        if cell in retainers:
            return RailConstructionExitIdentifier(retainers[cell], HexVector(0, 0),
                                                  edge(world_dir), PORT_Y)
        return rail_end(course, cell, world_dir)

    rails = tuple(
        RailConstructionData(end(a, d), end(b, (d + 3) % 6), RailKind.STRAIGHT)
        for ring in rings
        for a, b, d in zip(ring.stops[:3], ring.stops[1:], ring.turns, strict=True)
    )
    return dataclasses.replace(course, rail_construction_data=rails)


def board() -> tuple[tuple[Ring, ...], Course]:
    rings = place()
    return rings, build(rings)


def set_excess(course: Course, inventory: Inventory = PRO_VERTICAL_STARTER_SET) -> dict[str, list]:
    """What the board holds past Colby's set, as [placed, in the set]: the app counts
    nothing, so the board plays; the table could not hold it."""
    from collections import Counter

    from traxgen.heights import node_heights
    from traxgen.inventory import PillarKind, RailLength

    placed = Counter(n.kind for n in node_heights(course))
    small = sum(n.node.construction_data.height_in_small_stacker for n in node_heights(course))
    out: dict[str, list] = {}
    for kind, count in placed.items():
        have = {TileKind.STACKER_TOWER_CLOSED: inventory.structural.pillar_count(PillarKind.CLOSED),
                TileKind.STACKER_TOWER_OPENED: inventory.structural.pillar_count(PillarKind.OPENED),
                }.get(kind, inventory.tiles.get(kind, 0))
        if count > have:
            out[kind.name] = [count, have]
    set_small = 2 * inventory.tiles[TileKind.STACKER] + inventory.tiles[TileKind.STACKER_SMALL]
    if small > set_small:
        out["small stackers' height"] = [small, set_small]
    lengths = {LONG: RailLength.LONG, MEDIUM: RailLength.MEDIUM}
    by_length = Counter(lengths[n] for n, _ in _ring_rails(course))
    for length, count in by_length.items():
        have = inventory.straight_rail_limits[length]
        if count > have:
            out[f"{length.name} rails"] = [count, have]
    return out


def _ring_rails(course: Course) -> list[tuple[int, float]]:
    """(cells apart, drop) per STRAIGHT rail, read the validator's way (towers at 14)."""
    return [(r.cells, r.drop) for _, r in rails_of(course, False)]


# --- the manifest -------------------------------------------------------------------

READING = (
    "Per ring, what the play shows at each tower height, declared before any run. "
    "`rails_drawn` gives each rule's verdict on the ring's three rails (pad to tower, tower "
    "to low curve, low curve to basin). A finish on a tower ring beside a finished control "
    "pins a tower at 14 small stackers. No marble on a tower ring is a tower of 13 or less, "
    "or a rail end at a tower the app does not draw; a stop at the tower is 15 or more, or "
    "a curve on a tower that does not carry. A control that does not finish voids the "
    "tower rings' readings. Every rail is drawable under the length rule (all three points) "
    "and under the validator's drop rule, which reads a tower as 14."
)


def ring_row(ring: Ring) -> dict[str, object]:
    pad, tower, low, basin = ring.stops
    return {
        "name": ring.name,
        "support": ring.support.name if ring.support else f"{TOWER_SMALL} small stackers",
        "pad": [pad.y, pad.x], "tower": [tower.y, tower.x], "low": [low.y, low.x],
        "basin": [basin.y, basin.x], "turns": list(ring.turns),
        "rotations": list(ring.rotations()),
        "heights": {"pad": PAD, "tower_top": TOWER_SMALL, "low": LOW, "basin": 0},
        "readings": {
            str(t): {
                "reading": reading(ring, t), "where": WHERE[reading(ring, t)],
                "means": MEANS.get(reading(ring, t), ""),
                "drops": list(ring.drops(t)),
                "rails_drawn": {k: list(v) for k, v in rails_drawn(ring, t).items()},
            }
            for t in TOWER_HEIGHTS
        },
    }


def write_board(out_dir: Path = OUT_DIR, upload=None) -> Path:
    """Write the board's course and manifest; with `upload`, a code for a new sha256."""
    from traxgen.parser import parse_course
    from traxgen.validator import Severity, validate

    rings, course = board()
    data = serialize_course(course)
    if serialize_course(parse_course(data)) != data:
        raise AssertionError("round trip changed bytes")
    errors = [f"{v.rule.name}: {v.message}" for v in validate(course, BOARD_SET)
              if v.severity is Severity.ERROR]
    if errors:
        raise AssertionError(f"the validator refuses the board: {errors}")
    sha = hashlib.sha256(data).hexdigest()
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / MANIFEST
    old = json.loads(path.read_text()) if path.exists() else {}
    code = old.get("code") if old.get("sha256") == sha else None
    if code is None and upload is not None:
        code = upload(data)
    (out_dir / f"{BOARD}.course").write_bytes(data)
    row: dict[str, object] = {
        "reading": READING, "name": BOARD, "file": f"{BOARD}.course", "sha256": sha,
        "pieces": "every kind is in PRO Vertical Starter-Set (26832); counts are app-only",
        "past_the_set": set_excess(course),
        "rails": [
            {"cells": r.cells, "drop": r.drop,
             **{k: bool(rule(r)) for k, rule in RULES.items()}}
            for _, r in rails_of(course, False)
        ],
        "rings": [ring_row(r) for r in rings],
    }
    if code:
        row["code"] = code
    path.write_text(json.dumps(row, indent=2) + "\n")
    return path


# --- the judge ----------------------------------------------------------------------

@dataclass(frozen=True)
class Seen:
    """What one ring's run showed, from before-play and the last frame."""

    pad_px: int  # changed pixels at the pad head: its marble left
    low_px: int  # trail pixels at the low curve's top: a marble got there
    in_basin: bool  # a trail of the pad's ends in the ring's own basin
    trail: bool  # the pad has a trail at all


def observed(seen: Seen) -> str:
    """The ring's outcome in `outcome`'s words, or "unread".

    A marble that stops at the tower falls off it, so where its trail ends is not
    declared. What tells the stops apart is whether its trail reached the low curve.
    """
    if seen.in_basin:
        return FINISHED
    if not seen.trail:
        return NO_MARBLE if seen.pad_px <= PAD_MOVED else "unread"
    return AT_LOW if seen.low_px >= MIN_PIECE_PX else AT_TOWER


def pixels_near(mask, point: tuple[float, float], radius: float) -> int:
    """Trail-mask pixels within `radius` of `point`."""
    box = (round(point[0] - radius), round(point[1] - radius),
           round(point[0] + radius) + 1, round(point[1] + radius) + 1)
    crop = mask.crop(box)
    w = crop.width
    return sum(1 for i, v in enumerate(crop.tobytes())
               if v and math.dist((box[0] + i % w, box[1] + i // w), point) <= radius)


def judge(manifest: dict, frames_root: Path, out_dir: Path = OUT_DIR) -> list[str]:
    """One line per ring: what it showed, the tower heights that fit, and the control."""
    from PIL import Image

    from scripts.probe_trail_cases import newest_run
    from traxgen.parser import parse_course
    from traxgen.trail import read, trail_layout, trail_mask

    code = manifest.get("code")
    data = (out_dir / manifest["file"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != manifest["sha256"]:
        return [f"{manifest['name']}: course file does not match the manifest"]
    run = newest_run(frames_root / str(code)) if code else None
    meta = json.loads((run / "frames.json").read_text()) if run else {}
    if run is None or "error" in meta or not meta.get("frames"):
        return [f"{manifest['name']} {code}: no run ({meta.get('error', 'no frames')})"]
    layout = trail_layout(parse_course(data))
    before = Image.open(run / "before.png")
    last = Image.open(run / f"after_{int(meta['frames']) - 1:02d}.png")
    ends = read(before, last, layout.pads, layout.goals, layout.heights)
    mask = trail_mask(before, last)
    out = [f"{manifest['name']} {code} [{run.name}]: placement {placement_of(meta)}"]
    for ring in manifest["rings"]:
        pad, basin = ring["pad"], tuple(ring["basin"])
        mine = [e for e in ends if e.pad == f"pad {pad[0]},{pad[1]}" and e.end is not None]
        seen = Seen(
            pad_changed(before, last, pad, PAD),
            pixels_near(mask, screen_point(tuple(ring["low"]), LOW), HANDOFF_PX),
            any(e.goal == basin and e.in_goal for e in mine), bool(mine),
        )
        got = observed(seen)
        where = "; ".join(f"ends {e.distance_px} px from basin {e.goal}" for e in mine)
        line = (f"  {ring['name']}: {got} (pad {seen.pad_px} px, low curve {seen.low_px} px"
                f"{'; ' + where if where else ''})")
        if ring["name"] == "control":
            line += f"; declared {FINISHED}: {'yes' if got == FINISHED else 'NO'}"
        else:
            fit = [t for t, r in ring["readings"].items() if r["reading"] == got]
            line += f"; fits a tower of {', '.join(fit) or 'none of 13, 14, 15'}"
            line += f": {MEANS[got]}" if got in MEANS else ""
        out.append(line)
        if ring["name"] == "control" and got != FINISHED:
            out.append("  the control did not finish: the tower rings' readings say nothing")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true", help="upload the board if new")
    parser.add_argument("--judge", action="store_true", help="read the board's newest run")
    args = parser.parse_args(argv)
    path = OUT_DIR / MANIFEST
    if args.judge:
        for text in judge(json.loads(path.read_text()),
                          Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"):
            print(text)
        return 0
    upload = None
    if args.upload:
        from traxgen.uploader import upload_course_with_retry

        def upload(data: bytes) -> str:
            return upload_course_with_retry(data)[0]

    path = write_board(upload=upload)
    row = json.loads(path.read_text())
    print(f"{row['name']}: sha256 {row['sha256'][:12]} {row.get('code', '(not uploaded)')}")
    for ring in row["rings"]:
        said = "; ".join(f"{t}: {r['reading']}" for t, r in ring["readings"].items())
        print(f"  {ring['name']}: pad {ring['pad']} tower {ring['tower']} low {ring['low']} "
              f"basin {ring['basin']}; {said}")
    print(f"  past the set: {row['past_the_set']}")
    print(f"manifest: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
