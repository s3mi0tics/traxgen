"""Where each marble's trail ends, and whether that is a finish (s52-t4; deciding since s53-t7).

Path: traxgen/traxgen/trail.py

The app draws each marble's path as a trail that stays on screen after the run.
A marble finished when its trail ends in a goal. This is the finish signal the
harness trusts (Colby, s53): the celebration burst (`android.judge_finish`) is a
decoration the app sometimes plays in colours the counter misses, and screenshots
can fall between its frames (s53-t6, `X6XXWZV7FS`). The phone's log says nothing
when a marble lands (s53-t6). So the burst is a second opinion, and decides only
where the trail cannot be read.

Where the trail can be read: the standard square at its usual world position,
since cells reach the screen through `ring_board.screen_position`, fitted there
(D100). Launch pads are STARTER, goals GOAL_RAIL and GOAL_BASIN, the pieces whose
finish has been seen in a run (D093, D113). Any other start or goal piece, or any
other board, is refused rather than read through the wrong map.

A trail is pixels that changed between the frame before play and the last frame.
It breaks where it passes behind a piece, so pieces closer than GAP_PX are joined
into one trail (s55-t4). The launch pad's raised top hides a trail's first
stretch, so a trail belongs to a pad when any of its pixels is within NEAR_PX of
the pad's screen point. Its end is the end of the trail itself, found by walking
along it: of the two pixels farthest apart along the trail, the one farther from
the pad. The pixel farthest from the pad in a straight line lands mid-loop on a
trail that comes back (PROBOOK12, s55-t4). Pads less than about two cells apart
can claim each other's trails (s52-t4, ring boards).

A pad or goal on stacker towers is drawn higher on screen than its cell
(PROBOOK12's launch pad sits on two towers, 28 small stackers). Its screen point
is its cell's, raised RAISE_PX per small stacker (#37, s55-t4).

A goal rail catches a marble travelling one way only. A marble that rolls at a
turned rail stops against its foot, inside the goal's cell and nearer its centre
than real finishes (`NEJM79WSO7`, 11-12 px; s54-t6, #81). So an end at a goal
rail is a finish only when the trail's final stretch points the way the rail
catches. When it points elsewhere the trail is unread there, never a miss: a
trail can double back or vanish green on green (s54-t7, `95LZ9N3ISO`), so the
burst decides, labelled a guess (s55, Colby's pick of s54-t7's option 1).
"""

from __future__ import annotations

import io
import math
from collections import deque
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from PIL import Image, ImageChops, ImageFilter

from traxgen.android import FinishReading, FinishStatus
from traxgen.domain import Course
from traxgen.graph import course_plate_positions, placed_tiles
from traxgen.hex import HEX_DIRECTIONS, HexVector
from traxgen.plates import STANDARD_SQUARE
from traxgen.ring_board import TOOLBAR_RECTS, screen_position
from traxgen.types import TileKind

DIFF_MIN = 60  # summed |RGB| change, before -> last, that counts as trail
MIN_PIECE_PX = 40
NEAR_PX = 140.0
# Trail pieces this close are one trail broken behind a piece: the widest such
# gap on the PROBOOK12-family runs is ~9 px (s55-t4).
GAP_PX = 12
# Screen offset of one small stacker of height, (dx, dy) px. Geometric, from one
# frame: the lime tops of PROBOOK12's two plain two-tower stacks at (-3,2) and
# (-3,-1), 28 small each, against their cells' ground points (`PROBOOK12/before.png`,
# per stack (-0.61, -7.16) and (-0.71, -7.14)). Not fitted to any trail.
RAISE_PX = (-0.66, -7.15)
# A stacker tower is 14 small stackers tall (docs/refs/tree-node-height-semantics.md).
TOWER_SMALL = 14
TOWERS = frozenset({TileKind.STACKER_TOWER_CLOSED, TileKind.STACKER_TOWER_OPENED})
SMALL_HEIGHT = 0.36  # one small stacker, in the format's layer_height units

# In-goal cut, fitted on s52-t4's four runs (ends in goals 3-35 px; held in a
# switch one cell short, 60 px). Since then: generated routes 26-37 px (s52-t20,
# s53-t6), GOAL_BASIN 26-32 px from its centre (s52-t19).
IN_GOAL_PX = 45.0

LAUNCH_PADS = frozenset({TileKind.STARTER})
GOALS = frozenset({TileKind.GOAL_RAIL, TileKind.GOAL_BASIN})
# Start and goal pieces whose trail ending has never been seen in a run.
# The final stretch is the trail within one cell's shortest screen step of its end
# (62.5 px, world E/W): the rail's length plus the step into the cell. Taken from
# the screen map, not fitted; s54-t7 found every verdict the same at 45 and 90 px.
_ORIGIN = screen_position(HexVector(0, 0))
_STEPS = tuple(
    (screen_position(HexVector(*HEX_DIRECTIONS[d]))[0] - _ORIGIN[0],
     screen_position(HexVector(*HEX_DIRECTIONS[d]))[1] - _ORIGIN[1])
    for d in range(6)
)
STRETCH_PX = min(math.hypot(*v) for v in _STEPS)

UNREAD_ENDS = frozenset({
    TileKind.CATCH, TileKind.DOME_STARTER, TileKind.FINISH_TRIGGER, TileKind.FINISH_ARENA,
    TileKind.LIFT_SMALL, TileKind.LIFT_LARGE, TileKind.ELEVATOR,
})

Pixel = tuple[int, int]
Cell = tuple[int, int]


@dataclass(frozen=True)
class TrailEnd:
    pad: str
    end: Pixel | None
    goal: Cell | None
    distance_px: float | None
    pixels: int
    heading: int | None = None  # world direction of the final stretch; None: no end

    @property
    def in_goal(self) -> bool:
        return self.distance_px is not None and self.distance_px <= IN_GOAL_PX


@dataclass(frozen=True)
class TrailLayout:
    pads: tuple[tuple[str, Cell], ...]
    goals: tuple[Cell, ...]
    # Each GOAL_RAIL's cell and the travel direction it catches. A goal missing
    # here (GOAL_BASIN) catches from any side.
    catches: tuple[tuple[Cell, int], ...] = ()
    # Height in small stackers of each pad and goal standing above the ground;
    # a cell missing here is at ground level.
    heights: tuple[tuple[Cell, int], ...] = ()


class TrailUnreadableError(ValueError):
    """The course is somewhere the trail cannot be read; the message says why."""


@dataclass(frozen=True)
class TrailReading:
    finished: bool | None  # None: no verdict, the reason says why
    reason: str
    ends: tuple[TrailEnd, ...] = ()


def trail_mask(before: Image.Image, last: Image.Image) -> Image.Image:
    """1 where the frame changed enough to be trail, 0 elsewhere and under the toolbar."""
    r, g, b = ImageChops.difference(before.convert("RGB"), last.convert("RGB")).split()
    mask = ImageChops.add(ImageChops.add(r, g), b).point(lambda v: 1 if v > DIFF_MIN else 0)
    for rect in TOOLBAR_RECTS:
        mask.paste(0, rect)
    return mask


def pieces(mask: Image.Image) -> list[list[Pixel]]:
    """The mask's 8-connected pieces of at least MIN_PIECE_PX pixels."""
    w = mask.width
    on = {(i % w, i // w) for i, v in enumerate(mask.tobytes()) if v}
    out: list[list[Pixel]] = []
    while on:
        stack = [on.pop()]
        piece: list[Pixel] = []
        while stack:
            x, y = stack.pop()
            piece.append((x, y))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (x + dx, y + dy)
                    if n in on:
                        on.remove(n)
                        stack.append(n)
        if len(piece) >= MIN_PIECE_PX:
            out.append(piece)
    return out


def tile_heights(course: Course) -> Iterator[tuple[TileKind, Cell, int]]:
    """Every tile's kind, world cell and height in small stackers above the baseplate.

    A tile stands on its parent: its own `height_in_small_stacker` above the
    parent's top, which is the parent's height, plus TOWER_SMALL for a stacker
    tower. A layer above the baseplates adds its `layer_height` (5.04 = 14 small
    on a LARGE_LAYER); baseplates count as 0 whether the file says 0.0 (generated)
    or -0.2 (app-saved).
    """
    for layer in course.layer_construction_data:
        base = (
            0 if layer.layer_kind.name.startswith("BASE")
            else round(layer.layer_height / SMALL_HEIGHT)
        )
        for cell in layer.cell_construction_datas:
            world = layer.world_hex_position + cell.local_hex_position
            stack = [(cell.tree_node_data, base)]
            while stack:
                node, below = stack.pop()
                data = node.construction_data
                height = below + data.height_in_small_stacker
                yield data.kind, (world.y, world.x), height
                top = height + (TOWER_SMALL if data.kind in TOWERS else 0)
                stack.extend((child, top) for child in node.children)


def screen_point(cell: Cell, height: int = 0) -> tuple[float, float]:
    """Where a tile on `cell`, `height` small stackers up, is drawn on the standard square."""
    x, y = screen_position(HexVector(y=cell[0], x=cell[1]))
    return (x + RAISE_PX[0] * height, y + RAISE_PX[1] * height)


def heading(piece: Sequence[Pixel], end: Pixel) -> int | None:
    """The world direction the trail runs along on screen as it reaches `end`.

    Nearest of the six screen directions rather than a cosine cut: on screen they
    are not 60 degrees apart (NE and NW 37, E and SE 81), so no one cut is fair.
    None when the stretch has no length.
    """
    near = [q for q in piece if math.dist(q, end) <= STRETCH_PX]
    vx = end[0] - sum(q[0] for q in near) / len(near)
    vy = end[1] - sum(q[1] for q in near) / len(near)
    if math.hypot(vx, vy) == 0:
        return None
    return max(
        range(6), key=lambda d: (vx * _STEPS[d][0] + vy * _STEPS[d][1]) / math.hypot(*_STEPS[d])
    )


def catching_direction(rail_rotation: int) -> int:
    """The travel direction a goal rail at `rail_rotation` catches.

    `graph.goal_rotation_for` inverted: a rail at (d + 1) % 6 catches direction d.
    """
    return (rail_rotation + 5) % 6


def _trails(mask: Image.Image) -> tuple[set[Pixel], bytes, int, int]:
    """The mask's kept pixels (pieces of at least MIN_PIECE_PX) and the mask widened
    by GAP_PX, which a walk along a trail may cross where the trail broke."""
    kept: set[Pixel] = set()
    for piece in pieces(mask):
        kept.update(piece)
    wide = mask.point(lambda v: 255 * v).filter(ImageFilter.MaxFilter(GAP_PX + 1)).tobytes()
    return kept, wide, mask.width, mask.height


def _walk(start: Pixel, wide: bytes, w: int, h: int) -> dict[Pixel, int]:
    """Steps from `start` to every pixel reachable through the widened mask."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        step = dist[(x, y)] + 1
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                n = (x + dx, y + dy)
                if n not in dist and 0 <= n[0] < w and 0 <= n[1] < h and wide[n[1] * w + n[0]]:
                    dist[n] = step
                    queue.append(n)
    return dist


def read(
    before: Image.Image,
    last: Image.Image,
    pads: Sequence[tuple[str, Cell]],
    goals: Sequence[Cell],
    heights: Sequence[tuple[Cell, int]] = (),
) -> list[TrailEnd]:
    """Every trail near each pad, with its end and the nearest goal; `no trail` as end None.

    Each trail is followed on its own and belongs to the one pad it passes
    nearest, within NEAR_PX, so a pad with two routes gives two ends and a trail
    passing a second pad is not claimed twice. A trail's end is whichever of
    its two ends along the trail is farther from its pad.
    """
    high = dict(heights)
    kept, wide, w, h = _trails(trail_mask(before, last))
    goal_px = [(screen_point(cell, high.get(cell, 0)), cell) for cell in goals]
    centres = [(name, screen_point(cell, high.get(cell, 0))) for name, cell in pads]
    mine: dict[str, list[tuple[list[Pixel], dict[Pixel, int]]]] = {n: [] for n, _ in pads}
    left = set(kept)
    while left:
        reach = _walk(next(iter(left)), wide, w, h)
        trail = [q for q in left if q in reach]
        left -= set(trail)
        near = [
            (min(math.dist(q, c) for q in trail), name)
            for name, c in centres
        ]
        d, owner = min(near) if near else (math.inf, "")
        if d < NEAR_PX:
            mine[owner].append((trail, reach))
    out: list[TrailEnd] = []
    for name, centre in centres:
        if not mine[name]:
            out.append(TrailEnd(name, None, None, None, 0))
            continue
        for trail, reach in mine[name]:
            a = max(trail, key=lambda q: reach[q])
            back = _walk(a, wide, w, h)
            b = max(trail, key=lambda q: back[q])
            end = a if math.dist(a, centre) >= math.dist(b, centre) else b
            if goal_px:
                d, goal = min((math.dist(end, gp), gc) for gp, gc in goal_px)
                out.append(TrailEnd(name, end, goal, round(d, 1), len(trail), heading(trail, end)))
            else:
                out.append(TrailEnd(name, end, None, None, len(trail), heading(trail, end)))
    return out


def trail_layout(course: Course) -> TrailLayout:
    """The course's launch pads and goals as standard-square cells, or TrailUnreadableError."""
    plates = course_plate_positions(course)
    if plates != tuple(sorted(STANDARD_SQUARE)):
        raise TrailUnreadableError(
            f"not on the standard square at its usual place (plates {list(plates)})"
        )
    tiles = list(placed_tiles(course))
    unread = sorted({t.kind.name for t in tiles if t.kind in UNREAD_ENDS})
    if unread:
        raise TrailUnreadableError(f"no trail reading measured for {', '.join(unread)}")
    pads = tuple(
        (f"pad {t.world_pos.y},{t.world_pos.x}", (t.world_pos.y, t.world_pos.x))
        for t in tiles
        if t.kind in LAUNCH_PADS
    )
    goals = tuple((t.world_pos.y, t.world_pos.x) for t in tiles if t.kind in GOALS)
    if not pads or not goals:
        raise TrailUnreadableError("no launch pad or no goal")
    catches = tuple(
        ((t.world_pos.y, t.world_pos.x), catching_direction(t.hex_rotation))
        for t in tiles
        if t.kind is TileKind.GOAL_RAIL
    )
    ends = LAUNCH_PADS | GOALS
    heights = tuple(
        sorted({(cell, h) for kind, cell, h in tile_heights(course) if kind in ends and h})
    )
    return TrailLayout(pads, goals, catches, heights)


def judge_trail(before_png: bytes, last_png: bytes, layout: TrailLayout) -> TrailReading:
    """Finished when every trail ends in a goal; not finished when any ends elsewhere.

    An end in a goal rail's cell whose final stretch does not point the way the
    rail catches is unread: no verdict, so the burst decides. A miss elsewhere
    still decides first, since that trail's reading is not in doubt.

    No trail at all is no verdict, never a miss: a run that left no trail on
    screen (#24) says nothing about where its marble went. A pad with no trail
    beside others that have one is a pad that loaded no marble, which the app
    does where a pad has no valid connection (s52-t19).
    """
    ends = read(
        Image.open(io.BytesIO(before_png)), Image.open(io.BytesIO(last_png)),
        layout.pads, layout.goals, layout.heights,
    )
    seen = [e for e in ends if e.end is not None]
    if not seen:
        return TrailReading(None, "no trail beside any launch pad", tuple(ends))
    out = [e for e in seen if not e.in_goal]
    if out:
        return TrailReading(
            False, f"{len(out)} of {len(seen)} trails end outside a goal", tuple(ends)
        )
    catch = dict(layout.catches)
    against = [e for e in seen if e.goal in catch and e.heading != catch[e.goal]]
    if against:
        return TrailReading(
            None,
            f"{len(against)} of {len(seen)} trails reach a goal rail"
            " against its catching direction",
            tuple(ends),
        )
    return TrailReading(True, f"{len(seen)} of {len(seen)} trails end in a goal", tuple(ends))


def decide_finish(trail: TrailReading | None, burst: FinishReading) -> tuple[FinishStatus, str]:
    """The finish verdict and where it came from: the trail when it has one, else the burst.

    A burst that is UNJUDGED means the run never played or had not ended, and a
    trail read then would be a run's middle, so that stands whatever the trail says.
    Where the trail is unread beside other trails, a finished burst is no verdict:
    it cannot say which marble it celebrated.
    """
    if burst.status is FinishStatus.UNJUDGED:
        return burst.status, f"run not judged: {burst.reason}"
    if trail is not None and trail.finished is not None:
        status = FinishStatus.FINISHED if trail.finished else FinishStatus.NOT_FINISHED
        return status, f"by trail: {trail.reason}"
    why = trail.reason if trail is not None else "no course file given"
    seen = sum(1 for e in trail.ends if e.end is not None) if trail is not None else 0
    if seen > 1 and burst.status is FinishStatus.FINISHED:
        # The burst is one celebration over the board (#66): with several trails
        # it may be another marble's, so it cannot finish the unread one (s55-t2:
        # WLTPUBTGFJ, W6FS6WRBNE). No burst at all still means none finished.
        return FinishStatus.UNJUDGED, (
            f"no verdict: the trail is unread ({why}) and a burst over {seen} trails"
            " cannot say whose it was"
        )
    return burst.status, f"by burst, a guess ({why})"
