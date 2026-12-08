"""Probe #46: does a small transparent level hold its tiles where a large one does? (s58-t13)

    uv run python -m scripts.probe_small_level            # build and write, no upload
    uv run python -m scripts.probe_small_level --upload   # also upload the board

A tile on a LARGE_LAYER stands one small stacker above the layer's rounded
`layer_height` (D128): s55-t52 played a launch pad 12 small stackers up with a
short rail onto a basin on a large level at 2.16, a fall of 5 under that
reading, and the app drew the rail. D128 applies the same raise to a
SMALL_LAYER from the corpus alone, and D131 counts a small level like a large
one; neither of Colby's sets has a small level, so neither was played. The app
draws every piece whoever owns it, so the emulator can.

One board, the two levels side by side, both at layer_height 2.16 (6 small
stackers) on three pillars, each holding two GOAL_BASINs at the same
level-local spots. Each basin is fed by a short STRAIGHT rail (2 cells) from a
launch pad on the baseplate: one pad at 12, one at 13. A short rail is drawn
within a fall of 5 and not drawn one past it (D123), and a pad whose only rail
is not drawn loads no marble. So where the level's tiles stand decides which
rails the app draws:

- tiles at the layer + 1 (D128): pad 12 drawn and finishes, pad 13 not drawn;
- at the layer + 0: neither drawn;
- at the layer + 2: both drawn.

The large level is the control: D128 says + 1, measured with pad 12. The answer
is whether the small level reads as its large twin, rail by rail. It is read
first from `before.png` (which rails are drawn), then from the trails (which
pads loaded a marble). Whether a small level counts against a set's
`transparent_levels` is an inventory question the app cannot answer.

Output: screenshots/small_level/board.course and board.json, with every test's
readings declared before any run.

Path: traxgen/scripts/probe_small_level.py
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from scripts.probe_rails import PLATES, PORT_Y, edge, rail_end, raised
from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.domain import (
    CellConstructionData,
    Course,
    LayerConstructionData,
    PillarConstructionData,
    RailConstructionData,
    RailConstructionExitIdentifier,
    TileTowerConstructionData,
    TileTowerTreeNodeData,
)
from traxgen.graph import STARTER_INTRINSIC_PORTS
from traxgen.heights import LEVEL_RAISE, SMALL_HEIGHT
from traxgen.hex import HexVector
from traxgen.layout import build_course, owning_plate, world_placements
from traxgen.ring_board import hex_distance, is_buildable, under_toolbar
from traxgen.route_search import LEVEL_PILLARS, basin_rotation
from traxgen.serializer import serialize_course
from traxgen.track_graph import RAIL_MAX_DROP
from traxgen.types import LayerKind, RailKind, TileKind

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "small_level"
COURSE = OUT_DIR / "board.course"
MANIFEST = OUT_DIR / "board.json"

LAYER_SMALL = 6  # both levels' layer_height in small stackers: 2.16, the level s55 played
RAIL = 2  # a short rail
LIMIT = RAIL_MAX_DROP[RAIL]  # 5: drawn within it, not drawn one past (D123)
# Where a tile on a level stands above its layer, in small stackers: what the board tells apart.
RAISES = (0, 1, 2)
# One pad at the limit under D128's raise, one a stacker higher.
PAD_HEIGHTS = (LAYER_SMALL + LEVEL_RAISE + LIMIT, LAYER_SMALL + LEVEL_RAISE + LIMIT + 1)
GAP = 3  # least hex distance between the two levels' groups of cells

Off = tuple[int, int]


@dataclass(frozen=True)
class Level:
    name: str
    kind: LayerKind
    layer_id: int
    radius: int
    pillars: tuple[Off, ...]  # level-local cells over the pillars; no tile stands on one (#43)

    @property
    def cells(self) -> tuple[Off, ...]:
        r = self.radius
        return tuple((y, x) for y in range(-r, r + 1) for x in range(-r, r + 1) if abs(y + x) <= r)


LEVELS = (
    Level("large", LayerKind.LARGE_LAYER, 1000, 2, LEVEL_PILLARS),
    # The corpus' commonest small-level pillars (460 of 752): the same three directions as
    # the large level's, NE, W and SE.
    Level("small", LayerKind.SMALL_LAYER, 1001, 1, ((-1, 1), (0, -1), (1, 0))),
)
# Each level's two basins: (direction of the spot from the level's centre, direction the rail
# runs out from it to its pad). Both spots are level edges off the pillars; the pad's
# rotation-0 port faces back along the rail.
SPOTS = ((0, 1), (2, 3))


@dataclass(frozen=True)
class Test:
    level: Level
    spot: int  # index into SPOTS
    pad_height: int

    @property
    def name(self) -> str:
        return f"{self.level.name}_pad{self.pad_height}"

    def drawn(self, raise_: int) -> bool:
        """Whether the app draws this rail if the level's tiles stand `raise_` above its layer."""
        fall = self.pad_height - (LAYER_SMALL + raise_)
        return 0 <= fall <= LIMIT


TESTS = tuple(Test(level, i, h) for level in LEVELS for i, h in enumerate(PAD_HEIGHTS))


@dataclass(frozen=True)
class Placed:
    test: Test
    centre: HexVector
    basin: HexVector
    rail_cell: HexVector  # the cell the rail passes over
    pad: HexVector
    travel: int  # the marble's direction along the rail


def step(cell: HexVector, direction: int, n: int) -> HexVector:
    for _ in range(n):
        cell = cell.neighbor(direction)
    return cell


def place(test: Test, centre: HexVector) -> Placed:
    spot_dir, away = SPOTS[test.spot]
    basin = step(centre, spot_dir, test.level.radius)
    travel = (away + 3) % 6
    assert travel in STARTER_INTRINSIC_PORTS  # the pad faces the rail at rotation 0
    return Placed(test, centre, basin, basin.neighbor(away), step(basin, away, RAIL), travel)


def group(level: Level, centre: HexVector) -> tuple[list[HexVector], list[Placed]]:
    """The level's footprint and its tests placed around `centre`."""
    footprint = [centre + HexVector(*o) for o in level.cells]
    return footprint, [place(t, centre) for t in TESTS if t.level is level]


def fits(footprint: list[HexVector], placed: list[Placed]) -> bool:
    cells = footprint + [c for p in placed for c in (p.rail_cell, p.pad)]
    if not all(is_buildable(PLATES, c) and not under_toolbar(c) for c in cells):
        return False
    if any(c in footprint for p in placed for c in (p.rail_cell, p.pad)):
        return False
    # Only the rail is on a pad's port side: its other two ports face no tile and no level.
    near = set(footprint) | {p.pad for p in placed}
    for p in placed:
        others = [p.pad.neighbor(d) for d in STARTER_INTRINSIC_PORTS if d != p.travel]
        if any(c in near for c in others):
            return False
    return True


def layout() -> list[tuple[Level, HexVector, list[HexVector], list[Placed]]]:
    """Each level at the first centre (by y, x) where its footprint, rails and pads are
    buildable and clear of the toolbar, GAP from the level placed before it."""
    candidates = sorted(
        {p + HexVector(y=y, x=x) for p in PLATES for y in range(-6, 1) for x in range(6)},
        key=lambda c: (c.y, c.x),
    )
    out: list[tuple[Level, HexVector, list[HexVector], list[Placed]]] = []
    taken: list[HexVector] = []
    for level in LEVELS:
        for centre in candidates:
            footprint, placed = group(level, centre)
            if not fits(footprint, placed):
                continue
            cells = footprint + [c for p in placed for c in (p.rail_cell, p.pad)]
            if any(hex_distance(c, t) < GAP for c in cells for t in taken):
                continue
            out.append((level, centre, footprint, placed))
            taken += cells
            break
        else:
            raise LookupError(f"no room for the {level.name} level")
    return out


def build_board() -> tuple[Course, list[Placed]]:
    """The board and its tests, placed."""
    groups = layout()
    placed = [p for *_, ps in groups for p in ps]
    base = raised(
        build_course(
            plate_world_positions=PLATES,
            tiles=world_placements(PLATES, [(TileKind.STARTER, p.pad, 0) for p in placed]),
            title="traxgen-small-level",
        ),
        {p.pad: p.test.pad_height for p in placed},
    )
    layers = list(base.layer_construction_data)
    pillars = []
    for level, centre, _, ps in groups:
        cells = tuple(
            CellConstructionData(p.basin - centre, TileTowerTreeNodeData(
                0, TileTowerConstructionData(
                    kind=TileKind.GOAL_BASIN, height_in_small_stacker=0,
                    hex_rotation=basin_rotation(p.travel),
                ),
            ))
            for p in ps
        )
        layers.append(LayerConstructionData(
            level.layer_id, level.kind, LAYER_SMALL * SMALL_HEIGHT, centre, cells,
        ))
        for y, x in level.pillars:
            found = owning_plate(PLATES, centre + HexVector(y=y, x=x))
            assert found is not None
            index, local = found
            pillars.append(PillarConstructionData(
                base.layer_construction_data[index].layer_id, local, level.layer_id,
                HexVector(y=y, x=x),
            ))
    rails = tuple(
        RailConstructionData(
            rail_end(base, p.pad, p.travel),
            RailConstructionExitIdentifier(
                p.test.level.layer_id, p.basin - p.centre, edge((p.travel + 3) % 6), PORT_Y,
            ),
            RailKind.STRAIGHT,
        )
        for p in placed
    )
    course = dataclasses.replace(
        base, layer_construction_data=tuple(layers), pillar_construction_data=tuple(pillars),
        rail_construction_data=rails,
    )
    return course, placed


def reading(p: Placed, raise_: int) -> str:
    """What the frames show for one rail if the level's tiles stand `raise_` above its layer."""
    where = f"pad ({p.pad.y}, {p.pad.x}) -> basin ({p.basin.y}, {p.basin.x})"
    over = f"({p.rail_cell.y}, {p.rail_cell.x})"
    if p.test.drawn(raise_):
        return f"{where}: rail drawn over {over}; a trail into the basin"
    return f"{where}: no rail over {over}; no marble from the pad"


def manifest(data: bytes, placed: list[Placed]) -> dict[str, object]:
    """The board's record: bytes, and per rail what it shows under each raise."""
    rows = [
        {
            "name": p.test.name,
            "level": p.test.level.kind.name,
            "centre": [p.centre.y, p.centre.x],
            "pad": [p.pad.y, p.pad.x],
            "pad_height": p.test.pad_height,
            "basin": [p.basin.y, p.basin.x],
            "watch_cell": [p.rail_cell.y, p.rail_cell.x],
            "drawn_if_raise": {str(r): p.test.drawn(r) for r in RAISES},
            **{f"if_raise_{r}": reading(p, r) for r in RAISES},
        }
        for p in placed
    ]
    return {
        "question": "#46: does a SMALL_LAYER hold its tiles at the height a LARGE_LAYER does?",
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "layer_height_small": LAYER_SMALL,
        "rail_length": RAIL,
        "tests": rows,
        "if_yes": (
            "each small_* rail reads as its large_* twin: drawn or not in before.png, and a "
            f"marble or none; by D128 (raise {LEVEL_RAISE}), pad {PAD_HEIGHTS[0]} drawn and "
            f"finishes, pad {PAD_HEIGHTS[1]} not drawn and loads no marble"
        ),
        "if_no": (
            "a small_* rail reads unlike its large_* twin; small pad "
            f"{PAD_HEIGHTS[0]} not drawn means its tiles stand lower (raise 0); small pad "
            f"{PAD_HEIGHTS[1]} drawn means higher (raise 2 or more)"
        ),
        "neither": (
            "a large_* rail reads against its if_raise_1 line: the control fails, and the small "
            "level is read against what the large one did, not against D128. No small level in "
            "before.png: the app did not draw it, and the board says nothing about heights. "
            "Nothing drawn on either level: the board did not load"
        ),
        "trail_note": (
            "the trail reader stands the small level's basin at raise 1, the value under test; "
            "read which rails are drawn and which pads load, not its in-goal distance"
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true", help="upload the board (one upload)")
    args = parser.parse_args(argv)

    course, placed = build_board()
    data = serialize_course(course)
    record = manifest(data, placed)
    old = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    if old.get("sha256") == record["sha256"] and old.get("code"):
        record["code"] = old["code"]
    elif args.upload:
        from traxgen.uploader import upload_course_with_retry

        record["code"], _attempts = upload_course_with_retry(data)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    COURSE.write_bytes(data)
    MANIFEST.write_text(json.dumps(record, indent=2) + "\n")
    for row in record["tests"]:
        print(f"{row['name']}: {row['if_raise_1']}")
    print(f"{len(data)} B sha256 {record['sha256'][:12]} code {record.get('code', '-')}")
    print(f"manifest: {MANIFEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
