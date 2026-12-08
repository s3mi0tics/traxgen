"""Why do app-saved corpus courses hold STRAIGHT rails past their drop limit? (#39, s55-t39)

    uv run python -m scripts.probe_corpus_rails            # flagged rails, formula table
    uv run python -m scripts.probe_corpus_rails --repro    # also write the live repro course
    uv run python -m scripts.probe_corpus_rails --last     # the rails still past after +1 (s55-t71)

`--last` reads rails the validator's way (layer cells and stacker-tower tops, the
level raise included) and, for each of FAR_PAST, prints every node in both end
cells, the other rails at each end, nearby levels, every alternative node
reading and whether any puts the rail within its limit, then how far past its
limit every flagged rail in the corpus sits.

RAIL_DROP_LIMIT (`traxgen.validator`) flags 8 app-saved corpus courses. This
reads every STRAIGHT rail in the corpus whose two ends resolve to one tile each,
prints both ends of each rail the current reading flags (layer kind, raw
layer_height, tile, tree chain, port height, save version), and scores
alternative readings of a level's height: how many rails each puts past the
limit, and which of today's flagged rails it clears. A reading is supported
when it clears flagged rails without newly flagging others.

A rail end's height, in small stackers above the baseplate, is the layer's base
(the part under test), plus the tile's height in its tree
(`heights.tile_heights`' rule: each node's `height_in_small_stacker`, plus 14
per stacker tower beneath it), plus the port's height on the tile's face.
`current` reproduces `traxgen.heights` exactly; the test suite pins that.

`--repro` writes one course to screenshots/corpus_rails/repro.course: the
simplest flagged shape (a short rail from a raised tile on a baseplate down
onto a tile on a LARGE_LAYER), at the drop the current reading calls one past
the limit. What each outcome means is in repro.json beside it.

Path: traxgen/scripts/probe_corpus_rails.py
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.domain import (
    Course,
    LayerConstructionData,
    PillarConstructionData,
    RailConstructionData,
    RailConstructionExitIdentifier,
    TileTowerTreeNodeData,
)
from traxgen.heights import SMALL_HEIGHT, TOWER_SMALL, TOWERS
from traxgen.hex import HexVector
from traxgen.ring_board import is_buildable, under_toolbar
from traxgen.types import LayerKind, RailKind, TileKind

CORPUS = Path.home() / "Claude/Projects/traxgen-corpus/raw"
OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "corpus_rails"
PORT_GROUND_Y = 0.27  # a ground port, above its piece's base
RAIL_MAX_RISE: dict[int, int] = {2: 5, 3: 7, 4: 8}  # the validator's limits (s55-t11, t19)
TOLERANCE = 0.01
BASE_PLATE_HEIGHT = -0.2  # an app-saved baseplate's layer_height

Cell = tuple[int, int]
LayerBase = Callable[[LayerKind, float], float]


@dataclass(frozen=True)
class End:
    """One rail end, resolved to the single tile on its cell."""

    layer_id: int
    layer_kind: LayerKind
    layer_height: float
    cell: Cell
    chain: tuple[tuple[TileKind, int], ...]  # root .. tile: (kind, height_in_small_stacker)
    exit_y: float

    @property
    def tile(self) -> TileKind:
        return self.chain[-1][0]

    @property
    def on_base(self) -> bool:
        return self.layer_kind.name.startswith("BASE")

    def tree_height(self) -> int:
        """The tile's height above its layer: every node's own height, plus a tower's 14."""
        return sum(h for _, h in self.chain) + sum(
            TOWER_SMALL for kind, _ in self.chain[:-1] if kind in TOWERS
        )

    def port(self) -> float:
        """The port's height on the tile's face, in small stackers."""
        return (self.exit_y - PORT_GROUND_Y) / SMALL_HEIGHT


@dataclass(frozen=True)
class Row:
    """One STRAIGHT rail with both ends resolved."""

    code: str
    version: int
    index: int
    length: int
    a: End
    b: End

    @property
    def limit(self) -> int:
        return RAIL_MAX_RISE[self.length]

    @property
    def levels(self) -> int:
        """How many of the rail's ends sit on a level (not a baseplate)."""
        return sum(not e.on_base for e in (self.a, self.b))


# --- readings of a layer's base ------------------------------------------------

def current(kind: LayerKind, height: float) -> float:
    """traxgen.heights: baseplates 0, a level round(layer_height / 0.36)."""
    return 0.0 if kind.name.startswith("BASE") else float(round(height / SMALL_HEIGHT))


def shifted(k: float) -> LayerBase:
    """A level `k` small stackers above the current reading; baseplates unchanged."""
    def base(kind: LayerKind, height: float) -> float:
        b = current(kind, height)
        return b if kind.name.startswith("BASE") else b + k
    return base


def from_plate(kind: LayerKind, height: float) -> float:
    """Every layer measured from the baseplate's own layer_height (-0.2), unrounded."""
    return 0.0 if kind.name.startswith("BASE") else (height - BASE_PLATE_HEIGHT) / SMALL_HEIGHT


def unrounded(kind: LayerKind, height: float) -> float:
    """A level at layer_height / 0.36, not rounded."""
    return 0.0 if kind.name.startswith("BASE") else height / SMALL_HEIGHT


FORMULAS: dict[str, LayerBase] = {
    "current": current,
    "level+0.5": shifted(0.5),
    "level+1": shifted(1),
    "level+2": shifted(2),
    "level-1": shifted(-1),
    "from_plate (lh+0.2)/0.36": from_plate,
    "unrounded lh/0.36": unrounded,
}


def end_height(end: End, base: LayerBase = current) -> float:
    """The end's height in small stackers above the baseplate, under `base`."""
    return base(end.layer_kind, end.layer_height) + end.tree_height() + end.port()


def delta(row: Row, base: LayerBase = current) -> float:
    """End a's height minus end b's."""
    return end_height(row.a, base) - end_height(row.b, base)


def over(row: Row, base: LayerBase = current) -> bool:
    """Is the rail past its limit under `base`? The validator's comparison."""
    return abs(delta(row, base)) > row.limit + TOLERANCE


# --- reading a course ------------------------------------------------------------

def chains(course: Course) -> dict[Cell, list[tuple[LayerConstructionData, tuple]]]:
    """Every tile's (layer, chain root .. tile) by world cell; balcony cells are not layers."""
    found: dict[Cell, list[tuple[LayerConstructionData, tuple]]] = {}
    for layer in course.layer_construction_data:
        for cell in layer.cell_construction_datas:
            world = layer.world_hex_position + cell.local_hex_position
            stack: list[tuple[TileTowerTreeNodeData, tuple]] = [(cell.tree_node_data, ())]
            while stack:
                node, above = stack.pop()
                data = node.construction_data
                chain = (*above, (data.kind, data.height_in_small_stacker))
                found.setdefault((world.y, world.x), []).append((layer, chain))
                stack.extend((child, chain) for child in node.children)
    return found


def resolve(course: Course, found: dict, end: RailConstructionExitIdentifier) -> End | None:
    """The end's single tile, or None when its retainer is no layer or its cell holds not one tile
    (the validator's rule for an end with no height)."""
    layers = {layer.layer_id: layer for layer in course.layer_construction_data}
    layer = layers.get(end.retainer_id)
    if layer is None:
        return None
    world = layer.world_hex_position + end.cell_local_hex_pos
    tiles = found.get((world.y, world.x), [])
    if len(tiles) != 1:
        return None
    _, chain = tiles[0]
    return End(
        layer_id=layer.layer_id, layer_kind=layer.layer_kind, layer_height=layer.layer_height,
        cell=(world.y, world.x), chain=chain, exit_y=end.exit_local_pos_y,
    )


def rows_of(code: str, course: Course) -> Iterator[Row]:
    """Every STRAIGHT rail in `course` the validator reads: both ends resolved, a known length."""
    found = chains(course)
    layers = {layer.layer_id: layer for layer in course.layer_construction_data}
    for index, rail in enumerate(course.rail_construction_data):
        if rail.rail_kind is not RailKind.STRAIGHT:
            continue
        e1, e2 = rail.exit_1_identifier, rail.exit_2_identifier
        if e1.retainer_id not in layers or e2.retainer_id not in layers:
            continue
        w1 = layers[e1.retainer_id].world_hex_position + e1.cell_local_hex_pos
        w2 = layers[e2.retainer_id].world_hex_position + e2.cell_local_hex_pos
        length = w1.distance_to(w2)
        a, b = resolve(course, found, e1), resolve(course, found, e2)
        if length not in RAIL_MAX_RISE or a is None or b is None:
            continue
        yield Row(code, int(course.header.version), index, length, a, b)


def load_corpus(root: Path = CORPUS) -> Iterator[tuple[str, Course]]:
    """Every corpus course that parses, by share code."""
    from traxgen.parser import parse_course

    for path in sorted(root.glob("*.course")):
        try:
            yield path.stem, parse_course(path.read_bytes())
        except Exception:  # some corpus files are eras the parser skips
            continue


# --- the comparison --------------------------------------------------------------

@dataclass(frozen=True)
class Score:
    name: str
    flagged: int  # rails past the limit under this reading
    cleared: int  # of the current reading's flagged rails, how many this one passes
    new: int  # rails this reading flags that the current one passes
    courses: int  # courses with a flagged rail


def score(rows: Sequence[Row], name: str, base: LayerBase) -> Score:
    now = {id(r) for r in rows if over(r, current)}
    then = {id(r) for r in rows if over(r, base)}
    codes = {r.code for r in rows if id(r) in then}
    return Score(name, len(then), len(now - then), len(then - now), len(codes))


def edge_counts(rows: Iterable[Row], base: LayerBase) -> Counter:
    """How far past (positive) or inside (negative) its limit each rail sits, rounded, for the
    rails within two of it: (levels on the rail, which end is lower, excess) -> count."""
    out: Counter = Counter()
    for r in rows:
        d = delta(r, base)
        excess = round(abs(d) - r.limit, 2)
        if excess < -2:
            continue
        lower = r.b if d > 0 else r.a
        where = "level-lower" if not lower.on_base else "base-lower"
        if abs(d) < TOLERANCE:
            where = "flat"
        out[(r.levels, where if r.levels == 1 else "-", excess)] += 1
    return out


def describe(row: Row, base: LayerBase = current) -> str:
    lines = [
        f"{row.code} v{row.version} rail {row.index}: length {row.length}, limit {row.limit}, "
        f"delta {delta(row, base):+.2f}"
    ]
    for name, e in (("a", row.a), ("b", row.b)):
        chain = " > ".join(f"{k.name}(h={h})" for k, h in e.chain)
        lines.append(
            f"  {name}: layer {e.layer_id} {e.layer_kind.name} layer_height={e.layer_height!r} "
            f"cell {e.cell} depth {len(e.chain) - 1}: {chain}; exit_y={e.exit_y:.3f} "
            f"(port {e.port():+.2f}); height {end_height(e, base):.2f}"
        )
    alts = ", ".join(f"{n} {delta(row, f):+.2f}" for n, f in FORMULAS.items() if n != "current")
    lines.append(f"  deltas under: {alts}")
    return "\n".join(lines)


@dataclass(frozen=True)
class Window:
    """The range of level offsets k (small stackers added to every level end) that keeps every
    rail joining a level to a baseplate within its limit."""

    low: float  # k must be at least this: the steepest rail falling onto a level
    high: float  # k must be at most this: the steepest rail falling onto a baseplate
    at_low: int  # rails that set `low`
    at_high: int  # rails that set `high`


def k_window(rows: Iterable[Row]) -> Window:
    """Raising a level end by k shortens a rail falling onto the level and lengthens one falling
    from it, so each rail joining a level to a baseplate bounds k from one side."""
    lows: list[float] = []
    highs: list[float] = []
    for r in rows:
        if r.levels != 1:
            continue
        level_end, base_end = (r.a, r.b) if not r.a.on_base else (r.b, r.a)
        fall = end_height(base_end) - end_height(level_end)  # positive: falling onto the level
        if abs(fall) < TOLERANCE:
            continue
        if fall > 0:
            lows.append(fall - r.limit)
        else:
            highs.append(r.limit + fall)
    low, high = max(lows), min(highs)
    return Window(
        low, high,
        sum(abs(x - low) < TOLERANCE for x in lows), sum(abs(x - high) < TOLERANCE for x in highs),
    )


# --- the live repro --------------------------------------------------------------

REPRO_LEVEL = 6  # level layer height (route_search.LEVEL_SMALL); its tiles stand at 7, D128
REPRO_DROP = 6  # one past a short rail's limit under the current reading
REPRO_RAIL = 2  # a short rail: the flagged shape of 6RLIRZ87RW, JLC8D7D7SJ and 2JCPSXVBWQ


def repro_layout() -> tuple[HexVector, HexVector, HexVector, int]:
    """(level centre, basin cell, pad cell, travel): the first level on the standard square whose
    cells and pillars are buildable, a basin on its edge (not a pillar corner), and a launch pad
    REPRO_RAIL cells straight out from it, off the level, facing it with a port at rotation 0."""
    from scripts.probe_rails import PLATES
    from traxgen.route_search import LEVEL_CELLS, LEVEL_PILLARS
    from traxgen.track_graph import STARTER_INTRINSIC_PORTS

    def usable(cell: HexVector) -> bool:
        return is_buildable(PLATES, cell) and not under_toolbar(cell)

    cells = sorted(
        {p + HexVector(y=y, x=x) for p in PLATES for y in range(-6, 1) for x in range(6)},
        key=lambda c: (c.y, c.x),
    )
    for centre in cells:
        footprint = {centre + HexVector(y=y, x=x) for y, x in LEVEL_CELLS}
        corners = {centre + HexVector(y=y, x=x) for y, x in LEVEL_PILLARS}
        if not all(usable(c) for c in footprint | corners):
            continue
        for spot in sorted(footprint - corners, key=lambda c: (c.y, c.x)):
            if spot.distance_to(centre) != 2:
                continue
            for away in range(6):
                line = [spot]
                for _ in range(REPRO_RAIL):
                    line.append(line[-1].neighbor(away))
                if any(c in footprint or not usable(c) for c in line[1:]):
                    continue
                travel = (away + 3) % 6
                if travel in STARTER_INTRINSIC_PORTS:
                    return centre, spot, line[-1], travel
    raise LookupError("no repro layout on the standard square")


def repro_course(drop: int = REPRO_DROP) -> Course:
    """A launch pad on the baseplate, REPRO_LEVEL + `drop` small stackers up, its short STRAIGHT
    rail falling onto a GOAL_BASIN at the edge of a LARGE_LAYER at layer_height
    REPRO_LEVEL * 0.36, on three pillars as route_search builds its levels."""
    from scripts.probe_rails import PLATES, PORT_Y, rail_end, raised
    from traxgen.domain import CellConstructionData, TileTowerConstructionData
    from traxgen.layout import build_course, owning_plate, world_placements
    from traxgen.route_search import LEVEL_ID, LEVEL_PILLARS, basin_rotation

    centre, spot, pad, travel = repro_layout()
    base = raised(
        build_course(
            plate_world_positions=PLATES,
            tiles=world_placements(PLATES, [(TileKind.STARTER, pad, 0)]),
            title=f"traxgen s55-t39 repro drop {drop}",
        ),
        {pad: REPRO_LEVEL + drop},
    )
    local = HexVector(y=spot.y - centre.y, x=spot.x - centre.x)
    level = LayerConstructionData(
        LEVEL_ID, LayerKind.LARGE_LAYER, REPRO_LEVEL * SMALL_HEIGHT, centre,
        (CellConstructionData(local, TileTowerTreeNodeData(0, TileTowerConstructionData(
            kind=TileKind.GOAL_BASIN, height_in_small_stacker=0,
            hex_rotation=basin_rotation(travel),
        ))),),
    )
    pillars = []
    for y, x in LEVEL_PILLARS:
        found = owning_plate(PLATES, centre + HexVector(y=y, x=x))
        assert found is not None
        index, plate_local = found
        pillars.append(PillarConstructionData(
            base.layer_construction_data[index].layer_id, plate_local, LEVEL_ID,
            HexVector(y=y, x=x),
        ))
    rail = RailConstructionData(
        rail_end(base, pad, travel),
        RailConstructionExitIdentifier(LEVEL_ID, local, (2 - (travel + 3)) % 6, PORT_Y),
        RailKind.STRAIGHT,
    )
    return dataclasses.replace(
        base,
        layer_construction_data=(*base.layer_construction_data, level),
        pillar_construction_data=tuple(pillars),
        rail_construction_data=(rail,),
    )


REPRO_NOTE = (
    "A STARTER on the baseplate at 12 small stackers; a short STRAIGHT rail into a GOAL_BASIN on "
    "the edge of a LARGE_LAYER at layer_height 2.16 (6 small stackers, route_search's level), on "
    "three pillars. traxgen.heights puts the basin at 6, a drop of 6: one past the short rail's "
    "limit of 5, which s55-t19 measured as not drawn between baseplate pieces. 'level+1' puts it "
    "at 7, a drop of 5, at the limit. Outcomes: (a) the rail is drawn and the marble finishes in "
    "the basin -> a level's tiles stand one small stacker above round(layer_height/0.36): the six "
    "one-past corpus rails are drawn, and heights.py should add 1 on LARGE/SMALL layers. (b) the "
    "rail is not drawn (no trail from the pad onto the level; the marble lost by the pad) -> the "
    "offset is less than 1 and those six rails are saved but not drawn. (c) the rail is drawn and "
    "the marble misses -> drawing says (a); the miss is about a basin on a level, not the limit. "
    "Control, if wanted: --drop 5 (5 under heights.py, 4 under level+1) should finish either way."
)


def write_repro(drop: int = REPRO_DROP, out_dir: Path = OUT_DIR) -> Path:
    """Write the repro course and a JSON note beside it; returns the course's path."""
    from traxgen.serializer import serialize_course

    out_dir.mkdir(parents=True, exist_ok=True)
    data = serialize_course(repro_course(drop))
    name = "repro" if drop == REPRO_DROP else f"repro_drop{drop}"
    path = out_dir / f"{name}.course"
    path.write_bytes(data)
    (out_dir / f"{name}.json").write_text(json.dumps({
        "file": path.name, "drop_under_heights_py": drop, "level_small": REPRO_LEVEL,
        "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "note": REPRO_NOTE,
    }, indent=2) + "\n")
    return path


# --- the last five (s55-t71) -----------------------------------------------------

# The rails RAIL_DROP_LIMIT still flags after the level raise (s55-t61): four short
# rails between baseplate root tiles 21-22 apart, and one 3-cell rail from a CROSS
# at 0 to a CURVE atop two stacker towers at 28.
LAST: tuple[tuple[str, int], ...] = (
    ("9AEECDMMIK", 2), ("EC5F4HNDRB", 5), ("EC5F4HNDRB", 14),
    ("KLISZQMOG4", 127), ("ANR3TFLSJG", 28),
)

# The same population in PIY8D8HQN4, which parses since s57-t4 taught the parser
# TileKind 94+ (a v5 course, generation ADVENT_2025). Its nine flagged rails join root
# tiles on baseplates, 16 to 29 past; no end is a piece the height model lacks: the
# ends are double, triple and big curves, vertical cannons and a multi-junction (s57-t9).
PIY_FAR: tuple[tuple[str, int], ...] = (
    ("PIY8D8HQN4", 53), ("PIY8D8HQN4", 73), ("PIY8D8HQN4", 86), ("PIY8D8HQN4", 95),
    ("PIY8D8HQN4", 97), ("PIY8D8HQN4", 108), ("PIY8D8HQN4", 123), ("PIY8D8HQN4", 146),
    ("PIY8D8HQN4", 161),
)

# Every rail the validator flags in the corpus: all of them 16 or more past the limit.
FAR_PAST: tuple[tuple[str, int], ...] = LAST + PIY_FAR


@dataclass(frozen=True)
class Node:
    """One tile tree node in a world cell, with traxgen.heights' height for it."""

    layer_id: int
    kind: TileKind
    own: int  # height_in_small_stacker
    height: int  # small stackers above the baseplate
    retainer_id: int | None
    children: int


@dataclass(frozen=True)
class Read:
    """One STRAIGHT rail as the validator reads it: both ends' heights, port included."""

    index: int
    length: int
    cells: tuple[Cell, Cell]
    heights: tuple[float, float]

    @property
    def limit(self) -> int:
        return RAIL_MAX_RISE[self.length]

    @property
    def excess(self) -> float:
        """How far past its limit the rail is (negative: inside it)."""
        return abs(self.heights[0] - self.heights[1]) - self.limit


def validator_reads(course: Course) -> Iterator[Read]:
    """Every STRAIGHT rail the validator's RAIL_DROP_LIMIT reads, with the heights it reads
    (traxgen.validator's own resolution: layer cells and stacker-tower tops)."""
    from traxgen.validator import _rail_end_heights, _resolve_retainer_world_positions

    retainers = _resolve_retainer_world_positions(course)
    heights = _rail_end_heights(course)

    def height(end: RailConstructionExitIdentifier) -> float | None:
        local = end.cell_local_hex_pos
        tile = heights.get((end.retainer_id, local.y, local.x))
        if tile is None:
            return None
        return tile + (end.exit_local_pos_y - PORT_GROUND_Y) / SMALL_HEIGHT

    for index, rail in enumerate(course.rail_construction_data):
        if rail.rail_kind is not RailKind.STRAIGHT:
            continue
        a, b = rail.exit_1_identifier, rail.exit_2_identifier
        if a.retainer_id not in retainers or b.retainer_id not in retainers:
            continue
        wa = retainers[a.retainer_id] + a.cell_local_hex_pos
        wb = retainers[b.retainer_id] + b.cell_local_hex_pos
        length = wa.distance_to(wb)
        ha, hb = height(a), height(b)
        if length not in RAIL_MAX_RISE or ha is None or hb is None:
            continue
        yield Read(index, length, ((wa.y, wa.x), (wb.y, wb.x)), (ha, hb))


def nodes_at(course: Course, cell: Cell) -> list[Node]:
    """Every tile tree node standing in world `cell`, any layer, root first."""
    from traxgen.heights import node_heights

    return [
        Node(n.layer.layer_id, n.kind, n.node.construction_data.height_in_small_stacker,
             n.height, n.node.construction_data.retainer_id, len(n.node.children))
        for n in node_heights(course) if n.world_cell == cell
    ]


def end_alternatives(course: Course, cell: Cell, port: float) -> dict[str, float]:
    """Every height a rail end in `cell` could be read at: each node in the cell, and for a
    stacker tower also its top (where a pillar or the next piece stands), port added."""
    out: dict[str, float] = {}
    for n in nodes_at(course, cell):
        out[f"{n.kind.name}@{n.height}"] = n.height + port
        if n.kind in TOWERS:
            out[f"{n.kind.name}-top@{n.height + TOWER_SMALL}"] = n.height + TOWER_SMALL + port
    return out


def any_fit(a: dict[str, float], b: dict[str, float], limit: int) -> list[tuple[str, str]]:
    """The pairs of alternative readings that put the rail within `limit`."""
    return [(ka, kb) for ka, ha in a.items() for kb, hb in b.items()
            if abs(ha - hb) <= limit + TOLERANCE]


def neighbours(reads: Sequence[Read], cell: Cell, skip: int) -> list[tuple[Read, float]]:
    """The other read rails with an end in `cell`, each with its height at that end."""
    out = []
    for r in reads:
        if r.index == skip:
            continue
        for c, h in zip(r.cells, r.heights, strict=True):
            if c == cell:
                out.append((r, h))
    return out


def excess_counts(reads: Iterable[Read]) -> Counter:
    """Rails past their limit, by whole small stackers past it."""
    return Counter(round(r.excess) for r in reads if r.excess > TOLERANCE)


def describe_last(code: str, course: Course, index: int) -> str:
    """Everything about one of the LAST rails the corpus can say."""
    reads = list(validator_reads(course))
    (r,) = [x for x in reads if x.index == index]
    rail = course.rail_construction_data[index]
    levels = [
        la for la in course.layer_construction_data if not la.layer_kind.name.startswith("BASE")
    ]
    walls = course.wall_construction_data
    balconies = sum(len(w.balcony_construction_datas) for w in walls)
    lines = [
        f"{code} rail {index}: save v{int(course.header.version)} ({course.header.version.name}), "
        f"length {r.length}, limit {r.limit}, heights {r.heights[0]:.2f} and {r.heights[1]:.2f}, "
        f"excess {r.excess:+.2f}; course: {len(course.layer_construction_data)} layers "
        f"({len(levels)} levels), {len(course.rail_construction_data)} rails, "
        f"{len(course.pillar_construction_data)} pillars, {len(walls)} walls, "
        f"{balconies} balconies"
    ]
    alts = []
    for name, end, cell, h in (("a", rail.exit_1_identifier, r.cells[0], r.heights[0]),
                               ("b", rail.exit_2_identifier, r.cells[1], r.heights[1])):
        port = (end.exit_local_pos_y - PORT_GROUND_Y) / SMALL_HEIGHT
        lines.append(f"  {name}: retainer {end.retainer_id} local "
                     f"({end.cell_local_hex_pos.y},{end.cell_local_hex_pos.x}) world {cell} "
                     f"side {end.side_hex_rot} exit_y {end.exit_local_pos_y:.3f}; read at {h:.2f}")
        for n in nodes_at(course, cell):
            lines.append(f"     node: layer {n.layer_id} {n.kind.name} own h={n.own} -> {n.height}"
                         f" retainer={n.retainer_id} children={n.children}")
        near_levels = [
            (la.layer_id, la.layer_kind.name, round(la.layer_height / SMALL_HEIGHT))
            for la in levels
            if HexVector(y=cell[0], x=cell[1]).distance_to(la.world_hex_position) <= 3
        ]
        if near_levels:
            lines.append(f"     levels within 3 cells: {near_levels}")
        for other, oh in neighbours(reads, cell, index):
            far = other.heights[1] if other.cells[0] == cell else other.heights[0]
            ok = "within" if other.excess <= TOLERANCE else "PAST"
            lines.append(f"     other rail {other.index}: length {other.length}, here {oh:.2f}, "
                         f"far end {far:.2f}, {ok} its limit")
        alts.append(end_alternatives(course, cell, port))
    fits = any_fit(alts[0], alts[1], r.limit)
    lines.append(f"  alternative readings: a {sorted(alts[0])}, b {sorted(alts[1])}; "
                 f"within the limit: {fits or 'none'}")
    return "\n".join(lines)


def run_last(courses: Sequence[tuple[str, Course]]) -> None:
    by_code = dict(courses)
    for code, index in FAR_PAST:
        print(describe_last(code, by_code[code], index) + "\n")
    reads = [r for _, c in courses for r in validator_reads(c)]
    counts = excess_counts(reads)
    print(f"{len(reads)} STRAIGHT rails read the validator's way; past the limit, by whole "
          f"small stackers past it: {dict(sorted(counts.items()))}")


# --- the rebuild pairs (s58-t11) ---------------------------------------------------

# Each pair is the corpus course as saved ("with") and the same course minus the named
# rails ("without"): EC5F4HNDRB's two, PIY8D8HQN4's nine. Rail indexes are positions in
# `rail_construction_data`, the same indexes FAR_PAST uses.
PAIRS: dict[str, tuple[int, ...]] = {
    "EC5F4HNDRB": tuple(i for c, i in LAST if c == "EC5F4HNDRB"),
    "PIY8D8HQN4": tuple(i for _, i in PIY_FAR),
}

COMPARE = (
    "Play all four by link with the before-play frame kept. For each course, put "
    "`<code>_before_play.png` of the with-rails code beside the without-rails one's. "
    "If they look the same around the named rails' end cells (listed in `rails`), the "
    "app is not drawing those rails, so a rail far past its limit is saved and not drawn "
    "(#39). If the with-rails frame shows rails the other lacks, the app draws them and "
    "the height model is wrong for these ends."
)


def without_rails(course: Course, drop: Iterable[int]) -> Course:
    """`course` minus the rails at the given indexes; everything else is untouched."""
    gone = set(drop)
    missing = gone - set(range(len(course.rail_construction_data)))
    if missing:
        raise IndexError(f"no rail at {sorted(missing)}")
    kept = tuple(r for i, r in enumerate(course.rail_construction_data) if i not in gone)
    return dataclasses.replace(course, rail_construction_data=kept)


def write_pairs(
    root: Path = CORPUS,
    out_dir: Path = OUT_DIR,
    upload: Callable[[bytes], str] | None = None,
    pairs: dict[str, tuple[int, ...]] | None = None,
) -> Path:
    """Write each pair's two courses and `pairs.json`; with `upload`, record each code too."""
    from traxgen.parser import parse_course
    from traxgen.serializer import serialize_course

    out_dir.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, object] = {"compare": COMPARE, "pairs": []}
    for code, drop in (pairs or PAIRS).items():
        original = (root / f"{code}.course").read_bytes()
        course = parse_course(original)
        reads = {r.index: r for r in validator_reads(course)}
        entry: dict[str, object] = {
            "source": code,
            "corpus_sha256": hashlib.sha256(original).hexdigest(),
            "reserialised_equals_corpus": serialize_course(course) == original,
            "rails": [
                {"index": i, "cells": reads[i].cells if i in reads else None,
                 "heights": reads[i].heights if i in reads else None}
                for i in drop
            ],
        }
        for label, variant in (("with", course), ("without", without_rails(course, drop))):
            data = serialize_course(variant)
            path = out_dir / f"{code}_{label}_rails.course"
            path.write_bytes(data)
            entry[label] = {
                "file": path.name, "sha256": hashlib.sha256(data).hexdigest(),
                "bytes": len(data), "rail_count": len(variant.rail_construction_data),
                "code": upload(data) if upload else None,
            }
        manifest["pairs"].append(entry)  # type: ignore[union-attr]
    path = out_dir / "pairs.json"
    path.write_text(json.dumps(manifest, indent=2) + "\n")
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repro", action="store_true", help="write the live repro course only")
    parser.add_argument("--last", action="store_true",
                        help="the rails still past the limit after the level raise")
    parser.add_argument("--pairs", action="store_true",
                        help="write the with/without-rails courses for EC5F4HNDRB and PIY8D8HQN4")
    parser.add_argument("--upload", action="store_true", help="with --pairs: upload (4 courses)")
    parser.add_argument("--drop", type=int, default=REPRO_DROP, help="the repro's drop")
    parser.add_argument("--root", type=Path, default=CORPUS)
    parser.add_argument("--out", type=Path, default=OUT_DIR, help="where --repro writes")
    args = parser.parse_args(argv)

    if args.repro:
        print(f"wrote {write_repro(args.drop, args.out)}")
        return 0
    if args.pairs:
        from traxgen.uploader import upload_course

        print(f"wrote {write_pairs(args.root, args.out, upload_course if args.upload else None)}")
        return 0
    courses = list(load_corpus(args.root))
    if args.last:
        run_last(courses)
        return 0
    rows =[r for code, c in courses for r in rows_of(code, c)]
    flagged = [r for r in rows if over(r)]
    print(f"{len(courses)} courses parsed, {len(rows)} STRAIGHT rails read, "
          f"{len(flagged)} past the limit in {len({r.code for r in flagged})} courses; "
          f"{sum(r.levels == 1 for r in rows)} join a level to a baseplate\n")
    for r in flagged:
        print(describe(r))
    print("\nreading                    flagged  cleared  new  courses")
    for name, base in FORMULAS.items():
        s = score(rows, name, base)
        print(f"{name:26} {s.flagged:7} {s.cleared:8} {s.new:4} {s.courses:8}")
    w = k_window(rows)
    print(f"\nlevel offset k keeping every level-to-baseplate rail within its limit: "
          f"{w.low:+.2f} <= k <= {w.high:+.2f} (set by {w.at_low} and {w.at_high} rails)")
    for name in ("current", "level+1"):
        print(f"\nrails within 2 of the limit, {name}: (levels, lower end, excess) -> count")
        for key, n in sorted(edge_counts(rows, FORMULAS[name]).items()):
            print(f"  {key}: {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
