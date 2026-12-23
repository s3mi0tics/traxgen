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
other board, is refused rather than read through the wrong map. A GOAL_BASIN is drawn
9-25 px from its cell's point on that map, so it is read where it is drawn
(`piece_point`, `BASIN_SCREEN`; s59-t39, t41).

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

A DROP, SPIRAL or funnel on a transparent level drops the marble out of sight
into the CATCH below it (s55-t26), so a route there is two trails: the pad's,
which ends in the drop piece, and the CATCH's, from its exit to the goal. The
CATCH is a second origin, and a trail ending within HANDOFF_PX of a drop piece's
column (its screen point and one cell step up the screen above it: a SPIRAL's
trail circles its bowl there, s55-t60) hands its marble on rather than being
judged (s55-t40). A trail that starts in the CATCH's cell is the CATCH's, however
near a pad stands, unless a pad is drawn over that CATCH (PAD_OVER_CATCH_PX), where
the pad's own trail starts in the cell too; and where a trail leaves the CATCH and
only one leaves the pads, that one handed its marble on when it went into the drop
piece: it comes within INTO_DROP_PX of the column and ends within ON_DROP_PX of it.
It can end outside the column's band: at a SPIRAL's far rim, or below a DROP, where
the trail runs down through the piece (s59-t63, t68, t78). The reader does not count
marbles: two marbles from one pad whose trails are drawn as one are read as one.
All of this holds only where the
goal is drawn clear of the raised part of the route; elsewhere a trail on top of
the level and one on the ground land on the same pixels, and the course is refused.

Since s57-t21 the reading feeds a label rather than the hand-out itself (Colby, s57:
the track rules outrank seeing the ending). `read_run` reads the last frame and, where
it cannot tell, the earlier frames; `label_run` calls a run *verified* when its trail
is seen to end in the goal and the graph checker calls the course VALID (s59-t53: the
camera and the rules must agree), *unverified valid* when the reader cannot tell but the
graph checker calls the course VALID and the play button is active, and *rejected*
otherwise. A seen miss is always rejected, and so is a seen finish on a course the
checker does not call VALID; the burst is recorded beside the label and
never decides it. Where the camera cannot see the goal (under the raised part of the
route, or a level's plate), the reading is no verdict marked *goal hidden*, and the
course goes into the goal-hidden bucket: unverified valid at best, to be verified by
the rules once they are complete (Colby, s59).
"""

from __future__ import annotations

import io
import math
import re
from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from PIL import Image, ImageChops, ImageFilter

from traxgen.android import FinishReading, FinishStatus
from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course
from traxgen.graph import course_plate_positions, placed_tiles
from traxgen.heights import layer_base, tile_heights
from traxgen.hex import HEX_DIRECTIONS, HexVector
from traxgen.ring_board import TOOLBAR_RECTS, screen_position
from traxgen.track_graph import TrackStatus, TrackVerdict
from traxgen.types import LayerKind, TileKind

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

# In-goal cut, fitted on s52-t4's four runs (ends in goals 3-35 px; held in a
# switch one cell short, 60 px). Since then: generated routes 26-37 px (s52-t20,
# s53-t6). GOAL_BASIN: 5.0-27.1 px from where the basin is drawn, over the 56 basin ends
# of the verified finishes among the 260 labelled runs on disk (s59-t41). s52-t19's
# 26-32 px, on 6ZX7WEFRTJ, were from the ring-map point: 14.4-14.6 px from the drawn one.
IN_GOAL_PX = 45.0

# Where the app draws a GOAL_BASIN on the standard square, (px, py) = row * (y, x, 1):
# s55-t54's basin calibration square, fitted on drawn basins (RMS 0.74 px), not on trails.
# `screen_position` was fitted on the ring board's goal rails (s46-t3) and puts a basin
# 9.4 px (at (7, -4)) to 24.7 px (at (-6, 4)) from where it is drawn, over the standard
# square's 114 cells (s59-t41). Near the E corner, on 53BGHGUWAD, KSI4JZPSIC and
# R4TEGL8DMT, the basin's lime floor centroid is 1.4-2.4 px from this map's point and
# 20.4-22.5 px from `screen_position`'s. A marble that entered from the down-right and
# stopped at the far rim then ended 45.6 px from the old point, 23.3 px from the basin
# (s59-t39).
BASIN_SCREEN: tuple[tuple[float, float, float], tuple[float, float, float]] = (
    (-81.38, 18.64, 1265.44),
    (-39.17, -60.14, 532.84),
)

LAUNCH_PADS = frozenset({TileKind.STARTER})
GOALS = frozenset({TileKind.GOAL_RAIL, TileKind.GOAL_BASIN})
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

# A trail's end is inside a piece's cell when it is within half that step of the
# piece's screen point; a marble whose trail ends there went into the piece.
HANDOFF_PX = STRETCH_PX / 2
# A drop piece stands up from its screen point, and a SPIRAL's trail circles its
# bowl above that point before the marble drops (s55-t60: ends 35-37 px up the
# screen). So the hand-off is a column: within HANDOFF_PX of the segment from the
# piece's screen point up the screen, along RAISE_PX's direction, one cell step
# (STRETCH_PX) long. The piece's drawn height is not measured; one cell step bounds
# it with the same yardstick the hidden-goal rule uses, not fitted to a run.
_UP = math.hypot(*RAISE_PX)
COLUMN_PX = (RAISE_PX[0] / _UP * STRETCH_PX, RAISE_PX[1] / _UP * STRETCH_PX)
# The second rule of `judge_trail` hands a pad's one trail on, when a trail leaves the
# CATCH, only if the trail went into the drop piece. Two distances say so, both chosen
# from the 159 saved level runs with a readable layout, where the rule's condition holds
# on 17 (s59-t63, t68, t78). Neither is a measured boundary, and nothing here was played
# to test them.
#
# How far from the drop piece's column the trail may end. The 17 end 2.1 to 41.6 px from
# it (`NXES54XAFM`, a SPIRAL's far rim), 8.4 px inside. The nearest saved pad trail that
# went through a drop piece and ended beyond is a miss, 56.0 px out, 6.0 px outside
# (`VPV5546NC4`: it ends at the CATCH's point); six more end 59.4 to 62.4 px out, one cell
# away, which is where s59-t68's limit of one cell step sat. The planted level miss
# `9SJW2ZA42P` drops its marble, which then stops on the ground: its two stretches are
# drawn as one trail, the pad's, ending 102.9 to 118.8 px out. No CATCH trail is named
# there, so the rule never meets it.
ON_DROP_PX = 50.0
# How near the column the trail must come, anywhere along it. The 17 come within 0.0 to
# 10.1 px (`AQNBHFD6BM`, a DROP), 9.9 px inside. A marble that bounces back off the piece
# comes no nearer than 30.9 px (`OCAU7YPZEU`; the other four such saved misses 32.6 to
# 49.1 px), 10.9 px outside. The end's distance alone does not tell those misses from a
# finish: they end 32.6 to 49.5 px out, among the finishes.
INTO_DROP_PX = 20.0
# How near its CATCH a launch pad is drawn before a trail that starts in the CATCH's cell
# may be the pad's own, so that the start cannot say which piece the trail left (`read`;
# s59-t78). Chosen from the pad-to-CATCH distances of the 114 saved level courses with a
# readable layout, not measured as a boundary. Nearer: 24.4 px (24 courses: the pad beside
# its drop piece, down the screen from it), then 74.6, 80.4 and 86.4 px (13 courses), the
# last 8.6 px inside. Farther: 109.4 px (`AMZOSGFDGO`), 14.4 px outside, then 110.7 to
# 218.9 px (76 courses). A pad's own trail has started up to 63.8 px from the pad's point
# on those runs, and the CATCH's cell reaches HANDOFF_PX from its point: 95.0 px together.
PAD_OVER_CATCH_PX = 95.0

# Pieces that drop a marble out of sight (s55-t26) into the CATCH in the same cell
# below; the trail picks up again where the marble leaves the CATCH (s55-t40).
DROPS = frozenset({TileKind.DROP, TileKind.SPIRAL, TileKind.THREE_ENTRANCE_FUNNEL})

# A see-through level's cells around its centre (s52-t7): LARGE_LAYER radius 2,
# SMALL_LAYER radius 1. `scripts/occlusion_census.py` keeps its own copy.
LEVEL_RADIUS = {LayerKind.LARGE_LAYER: 2, LayerKind.SMALL_LAYER: 1}

# Pieces whose trail the reader cannot follow: start and goal pieces never read in a
# run. A level alone is readable (PROBOOK12, s55-t4); a drop piece over a CATCH is
# read by the rules in `trail_layout` (s55-t40).
UNREAD_ENDS = frozenset({
    TileKind.DOME_STARTER, TileKind.FINISH_TRIGGER, TileKind.FINISH_ARENA,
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
    # How near the trail comes, anywhere along it, to the drop column nearest its end, px;
    # None with no end or no drop piece on the course. Like `pixels` and `heading` it is
    # of the pixels the end is read from: for a trail `read` takes as a pad's joined to
    # the CATCH's (s55-t70), those outside every cell and column, so 31.2 px or more.
    column_px: float | None = None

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
    # Each CATCH under a drop piece, named like a pad: a second origin, where the
    # marble's trail starts again after the drop (s55-t40).
    relays: tuple[tuple[str, Cell], ...] = ()
    # Each drop piece's cell and height: a trail ending there handed its marble on.
    drops: tuple[tuple[Cell, int], ...] = ()
    # The goals that are GOAL_BASINs, read where a basin is drawn (`piece_point`); a goal
    # missing here is read at its cell's screen point.
    basins: tuple[Cell, ...] = ()

    def goal_point(self, cell: Cell) -> tuple[float, float]:
        """Where the reader measures this layout's goal on `cell` from (`piece_point`)."""
        return piece_point(_goal_kind(cell, self.basins), cell, dict(self.heights).get(cell, 0))


class TrailUnreadableError(ValueError):
    """The course is somewhere the trail cannot be read; the message says why."""


@dataclass(frozen=True)
class TrailReading:
    finished: bool | None  # None: no verdict, the reason says why
    reason: str
    ends: tuple[TrailEnd, ...] = ()
    # The after_NN frame that decided, when an earlier frame did (`earlier_frames`);
    # None when the last frame did, or nothing did.
    frame: int | None = None
    # No verdict because the camera cannot see the goal (`read_run`): only the track
    # rules can pass such a course, the goal-hidden bucket (Colby, s59).
    goal_hidden: bool = False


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


def screen_point(cell: Cell, height: int = 0) -> tuple[float, float]:
    """Where a tile on `cell`, `height` small stackers up, is drawn on the standard square."""
    x, y = screen_position(HexVector(y=cell[0], x=cell[1]))
    return (x + RAISE_PX[0] * height, y + RAISE_PX[1] * height)


def piece_point(kind: TileKind, cell: Cell, height: int = 0) -> tuple[float, float]:
    """Where the reader places a piece of `kind` on `cell`, `height` small stackers up: a
    GOAL_BASIN where a basin is drawn (BASIN_SCREEN), any other piece at `screen_point`.
    Raised by RAISE_PX per small stacker either way."""
    if kind is not TileKind.GOAL_BASIN:
        return screen_point(cell, height)
    (a, b, c), (d, e, f) = BASIN_SCREEN
    y, x = cell
    return (a * y + b * x + c + RAISE_PX[0] * height, d * y + e * x + f + RAISE_PX[1] * height)


def _goal_kind(cell: Cell, basins: Sequence[Cell]) -> TileKind:
    """A layout's goal on `cell`: a GOAL_BASIN when `basins` names it, else a GOAL_RAIL."""
    return TileKind.GOAL_BASIN if cell in basins else TileKind.GOAL_RAIL


def drop_column(cell: Cell, height: int) -> tuple[tuple[float, float], tuple[float, float]]:
    """The screen segment a drop piece on `cell`, `height` small stackers up, stands on:
    its screen point, and one cell step straight up the screen from it."""
    x, y = screen_point(cell, height)
    return (x, y), (x + COLUMN_PX[0], y + COLUMN_PX[1])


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
    relays: Sequence[tuple[str, Cell]] = (),
    drops: Sequence[tuple[Cell, int]] = (),
    basins: Sequence[Cell] = (),
) -> list[TrailEnd]:
    """Every trail near each pad, with its end and the nearest goal; `no trail` as end None.

    A goal in `basins` is measured from where a basin is drawn (`piece_point`).

    Each trail is followed on its own and belongs to the one pad it passes
    nearest, within NEAR_PX, so a pad with two routes gives two ends and a trail
    passing a second pad is not claimed twice. A trail's end is whichever of
    its two ends along the trail is farther from its pad.

    With `relays` (CATCHes under drop pieces, s55-t40) a trail belongs by where it
    starts, not where it passes: to the pad nearest one of its two ends, within
    NEAR_PX, else to the relay nearest one of its ends, and its end is the other
    one. A trail from a pad through the drop piece to the goal passes the CATCH on
    the way, so nearness alone would give it to the CATCH and read it backwards.
    A trail so claimed whose start (its other end) lies in a CATCH's cell, within
    HANDOFF_PX of the CATCH's point, is that CATCH's: the trail out of a CATCH that
    stands within NEAR_PX of a pad (s59-t63: `AMZOSGFDGO`'s starts 16.6 px from its
    CATCH and 108.4 px from the pad). Its end is the same either way; the CATCH then
    has a trail of its own. Not where a pad is drawn over the CATCH, within
    PAD_OVER_CATCH_PX of its point (s59-t78): the pad's own trail starts in that
    CATCH's cell too (`JQAOFUC5K8`'s pad is drawn 24.4 px from its CATCH), so the
    start does not say which piece the trail left, and the pad keeps it.

    With `drops`, when no trail leaves any CATCH on its own, a trail whose end so
    chosen lies in a drop piece's column, and whose other end lies in no pad's or
    CATCH's cell (beyond HANDOFF_PX of each), ends at that other end. It is the
    pad's trail joined to the CATCH's where the pad stands beside the CATCH
    (s55-t70), so its pixels in those cells and columns are the pad's: its heading
    and length are read from the rest. Where the CATCH has its own trail, a pad's
    trail may start up to ~48 px from a raised pad's point (s55-t37), and is read
    as before.
    """
    high = dict(heights)
    kept, wide, w, h = _trails(trail_mask(before, last))
    goal_px = [
        (piece_point(_goal_kind(cell, basins), cell, high.get(cell, 0)), cell) for cell in goals
    ]
    centres = [(name, screen_point(cell, high.get(cell, 0))) for name, cell in pads]
    starts = [(name, screen_point(cell, high.get(cell, 0))) for name, cell in relays]
    columns = [drop_column(cell, h) for cell, h in drops]
    origins = [c for _, c in [*centres, *starts]]
    # The CATCHes no pad is drawn over: only there does a start in the CATCH's cell say
    # the trail left the CATCH (s59-t78).
    clear = [
        (n, s) for n, s in starts
        if all(math.dist(p, s) > PAD_OVER_CATCH_PX for _, p in centres)
    ]
    joined: list[tuple[str, int, Pixel, Pixel]] = []
    mine: dict[str, list[tuple[list[Pixel], Pixel]]] = {n: [] for n, _ in [*pads, *relays]}
    left = set(kept)
    while left:
        reach = _walk(next(iter(left)), wide, w, h)
        trail = [q for q in left if q in reach]
        left -= set(trail)
        a = max(trail, key=lambda q: reach[q])
        back = _walk(a, wide, w, h)
        b = max(trail, key=lambda q: back[q])
        if not relays:
            near = [(min(math.dist(q, c) for q in trail), name, c) for name, c in centres]
            d, owner, c = min(near) if near else (math.inf, "", (0.0, 0.0))
            if d < NEAR_PX:
                mine[owner].append((trail, a if math.dist(a, c) >= math.dist(b, c) else b))
            continue
        for group in (centres, starts):
            near = [
                (min(math.dist(a, c), math.dist(b, c)), name, c) for name, c in group
            ]
            d, owner, c = min(near) if near else (math.inf, "", (0.0, 0.0))
            if d < NEAR_PX:
                end, other = (a, b) if math.dist(a, c) >= math.dist(b, c) else (b, a)
                # A trail that starts in the cell of a CATCH no pad is drawn over left
                # that CATCH, however near a pad stands (s59-t63, t78).
                owner = next((n for n, s in clear if math.dist(other, s) <= HANDOFF_PX), owner)
                mine[owner].append((trail, end))
                joined.append((owner, len(mine[owner]) - 1, end, other))
                break
    if columns and not any(mine[name] for name, _ in relays):
        # No trail leaves any CATCH on its own: one joined to a pad's is the only place
        # the CATCH's can be.
        for owner, i, end, other in joined:
            if any(_segment_px(end, p, q) <= HANDOFF_PX for p, q in columns) and all(
                math.dist(other, o) > HANDOFF_PX for o in origins
            ):
                # Its final stretch is the CATCH trail's alone: the pixels in a pad's or
                # CATCH's cell or a drop column are the other trail's (s55-t70).
                own = [
                    q for q in mine[owner][i][0]
                    if all(math.dist(q, o) > HANDOFF_PX for o in origins)
                    and all(_segment_px(q, p, r) > HANDOFF_PX for p, r in columns)
                ]
                mine[owner][i] = (own if other in own else mine[owner][i][0], other)
    out: list[TrailEnd] = []
    for name, _ in [*centres, *starts]:
        if not mine[name]:
            out.append(TrailEnd(name, None, None, None, 0))
            continue
        for trail, end in mine[name]:
            way, col = heading(trail, end), _column_px(trail, end, columns)
            if goal_px:
                d, goal = min((math.dist(end, gp), gc) for gp, gc in goal_px)
                out.append(TrailEnd(name, end, goal, round(d, 1), len(trail), way, col))
            else:
                out.append(TrailEnd(name, end, None, None, len(trail), way, col))
    return out


def _column_px(
    trail: Sequence[Pixel], end: Pixel,
    columns: Sequence[tuple[tuple[float, float], tuple[float, float]]],
) -> float | None:
    """How near `trail` comes, anywhere along it, to the drop column nearest its `end`."""
    if not columns:
        return None
    a, b = min(columns, key=lambda c: _segment_px(end, *c))
    return round(min(_segment_px(q, a, b) for q in trail), 1)


def _segment_px(p: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
    """Screen distance from `p` to the segment `a`-`b`."""
    vx, vy = b[0] - a[0], b[1] - a[1]
    span = vx * vx + vy * vy
    t = 0.0 if span == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / span))
    return math.dist(p, (a[0] + t * vx, a[1] + t * vy))


def trail_layout(course: Course) -> TrailLayout:
    """The course's launch pads and goals as standard-square cells, or TrailUnreadableError.

    `layout_and_hidden`, with a goal drawn under the raised part of the route refused
    too: the last frame cannot say at which height a trail there ends.
    """
    layout, hidden = layout_and_hidden(course)
    if hidden:
        raise TrailUnreadableError(
            f"goal {hidden[0]} is drawn under the raised part of the route"
        )
    return layout


def layout_and_hidden(course: Course) -> tuple[TrailLayout, tuple[Cell, ...]]:
    """The course's layout, and the goals drawn under the raised part of the route.

    Raises TrailUnreadableError where no layout can be read at all. A drop piece
    (DROP, SPIRAL, the funnel) is read only over a CATCH in its own cell, the
    layout the search builds (s55-t32, t37): the trail stops at the drop piece and
    starts again where the marble leaves the CATCH. Anything else that holds one is
    refused, a CATCH fed from beside included (s55-t26: its trail curls, misread). A
    goal drawn within one cell step of a raised pad, a drop piece, or the line
    between them is *hidden*: a trail on top of the level ends there too, and the
    screen cannot say at which height (s55-t26's bounced rails ended 23-29 px from
    their basin). `trail_layout` refuses those; `read_run` reads them as no verdict,
    marked goal hidden (s59).
    """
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
    every = list(tile_heights(course))
    ends = LAUNCH_PADS | GOALS
    heights = tuple(sorted({(cell, h) for kind, cell, h in every if kind in ends and h}))
    drops = tuple(sorted({(cell, h) for kind, cell, h in every if kind in DROPS}))
    below = {cell for kind, cell, _ in every if kind is TileKind.CATCH}
    if {cell for cell, _ in drops} != below:
        raise TrailUnreadableError(
            "a drop piece with no CATCH below it, or a CATCH under no drop piece"
        )
    relays = tuple((f"catch {y},{x}", (y, x)) for y, x in sorted(below))
    basins = tuple((t.world_pos.y, t.world_pos.x) for t in tiles if t.kind is TileKind.GOAL_BASIN)
    layout = TrailLayout(pads, goals, catches, heights, relays, drops, basins)
    if not drops:
        return layout, ()
    raised = [screen_point(cell, h) for cell, h in heights if cell not in goals]
    tops = [screen_point(cell, h) for cell, h in drops]
    lines = [(a, b) for a in raised for b in tops] + [(p, p) for p in [*raised, *tops]]
    hidden = tuple(
        g for g in goals
        if any(_segment_px(layout.goal_point(g), a, b) < STRETCH_PX for a, b in lines)
    )
    return layout, hidden


def goals_under_level(course: Course) -> tuple[Cell, ...]:
    """The goals a see-through level's plate is drawn over: within HANDOFF_PX of one of
    the level's cells on screen, the level standing higher than the goal (s58-t6, #44).

    `layout_and_hidden` already covers pieces standing on a level and the line from a
    raised pad to a drop piece; the plate is the part it lacks. Where the reader reads
    the course, the plate alone finds the same goals as all of s57-t20's level rule
    (s58-t6: 5 of 5 runs on disk, 272 of 272 routes in the search sample).
    """
    high = {cell: (kind, h) for kind, cell, h in tile_heights(course) if kind in GOALS}
    out = []
    for goal, (kind, h) in high.items():
        point = piece_point(kind, goal, h)
        for layer in course.layer_construction_data:
            r = LEVEL_RADIUS.get(layer.layer_kind)
            if r is None or layer_base(layer) <= h:
                continue
            c = layer.world_hex_position
            cells = [
                HexVector(y=c.y + dy, x=c.x + dx)
                for dy in range(-r, r + 1)
                for dx in range(-r, r + 1)
                if HexVector(y=c.y + dy, x=c.x + dx).distance_to(c) <= r
            ]
            if any(
                math.dist(point, screen_point((v.y, v.x), layer_base(layer))) < HANDOFF_PX
                for v in cells
            ):
                out.append(goal)
                break
    return tuple(out)


def judge_trail(before_png: bytes, last_png: bytes, layout: TrailLayout) -> TrailReading:
    """Finished when every trail ends in a goal; not finished when any ends elsewhere.

    An end in a goal rail's cell whose final stretch does not point the way the
    rail catches is unread: no verdict, so the burst decides. A miss elsewhere
    still decides first, since that trail's reading is not in doubt.

    No trail at all is no verdict, never a miss: a run that left no trail on
    screen (#24) says nothing about where its marble went. A pad with no trail
    beside others that have one is a pad that loaded no marble, which the app
    does where a pad has no valid connection (s52-t19).

    A trail ending in a drop piece's column (`drop_column`) handed its marble to the
    CATCH below (s55-t40, t60): it is not judged, the CATCH's own trail is. A
    marble handed on with no other trail on screen went out of sight, which is no
    verdict.

    Where a CATCH's own trail is judged and exactly one trail leaves the pads, that
    pad trail handed its marble on too when it went into the drop piece: it comes
    within INTO_DROP_PX of the piece's column somewhere along it and ends within
    ON_DROP_PX of that column. A marble that left a CATCH came down its drop piece, and
    its stretch on top of the level can end outside the column's band, at a SPIRAL's
    far rim (`YT4A9TV4UK`, 36.2 px from the column) or below a DROP, where the trail
    runs down through the piece (`K2VFHAFPEO`, 31.5 px; s59-t63). A pad trail that
    ends farther off (s59-t68), or that never comes that near the column (a marble
    that stops short of the piece or bounces back off it, s59-t78), is judged where it
    ends. With two or more pad trails on screen this rule hands none on: each is
    judged unless it ends in the column's band, as above. A CATCH's trail the pad
    still claims (it starts outside the CATCH's cell or the pad is drawn over the
    CATCH, within NEAR_PX of the pad, s55-t60) is a pad trail in all of this.

    None of this counts marbles. Two marbles from one pad whose trails are drawn as one
    are read as one marble, so a finish read on a course whose pad launches two says
    nothing of the second. Where the first marble's stretch ends in the column's band
    the reader before s59-t63 read it so too; where it ends beside the band, within
    ON_DROP_PX, it is this rule that hands the trail on (s59-t78).
    """
    ends = read(
        Image.open(io.BytesIO(before_png)), Image.open(io.BytesIO(last_png)),
        layout.pads, layout.goals, layout.heights, layout.relays, layout.drops, layout.basins,
    )
    columns = [drop_column(cell, h) for cell, h in layout.drops]
    handed = [
        e for e in ends
        if e.end is not None
        and any(_segment_px(e.end, a, b) <= HANDOFF_PX for a, b in columns)
    ]
    relays = {name for name, _ in layout.relays}
    fed = [e for e in ends if e.end is not None and e.pad not in relays]
    if len(fed) == 1 and any(
        e.pad in relays and e.end is not None and e not in handed for e in ends
    ):
        # A trail leaves a CATCH and one trail leaves the pads: that one is the marble's
        # stretch on top of the level when it went into the drop piece, coming within
        # INTO_DROP_PX of its column and ending within ON_DROP_PX of it (s59-t63; the
        # end's distance, s59-t68; lowered, and the nearest approach, s59-t78).
        handed = [
            *handed,
            *(e for e in fed if e not in handed
              and e.column_px is not None and e.column_px <= INTO_DROP_PX
              and any(_segment_px(e.end, a, b) <= ON_DROP_PX for a, b in columns)),
        ]
    seen = [e for e in ends if e.end is not None and e not in handed]
    if handed and not seen:
        return TrailReading(
            None,
            f"{len(handed)} trails end in a drop piece and no trail leaves its CATCH",
            tuple(ends),
        )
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


# --- Earlier frames: where the trail stopped growing (s57-t21) ----------------------

# Of the trail drawn in the last frame that grew, this share must lie inside the goal.
EARLIER_IN_GOAL_SHARE = 0.9


def _grown(
    prev: Image.Image, cur: Image.Image, last: Image.Image, mask: Image.Image
) -> Image.Image:
    """255 where the trail grew in `cur`: trail in the last frame (`mask`, 0/1), changed
    since `prev`, and already as it looks in the last frame."""

    def changed(a: Image.Image, b: Image.Image) -> Image.Image:
        r, g, bb = ImageChops.difference(a, b).split()
        return ImageChops.add(ImageChops.add(r, g), bb).point(lambda v: 255 if v > DIFF_MIN else 0)

    return ImageChops.multiply(
        ImageChops.multiply(changed(prev, cur), mask.point(lambda v: 255 * v)),
        ImageChops.invert(changed(cur, last)),
    )


def growth(before_png: bytes, frames: Sequence[bytes]) -> list[list[Pixel]]:
    """Per after_NN frame, the trail pixels drawn in it (`_grown`); the last frame's
    entry is what grew between the last two captures."""
    before = Image.open(io.BytesIO(before_png)).convert("RGB")
    shots = [Image.open(io.BytesIO(b)).convert("RGB") for b in frames]
    last = shots[-1]
    mask = trail_mask(before, last)
    w = before.width
    out: list[list[Pixel]] = []
    for i, cur in enumerate(shots):
        prev = before if i == 0 else shots[i - 1]
        data = _grown(prev, cur, last, mask).tobytes()
        out.append([(m.start() % w, m.start() // w) for m in re.finditer(rb"[^\x00]", data)])
    return out


def earlier_frames(
    before_png: bytes, frames: Sequence[bytes], layout: TrailLayout
) -> TrailReading | None:
    """Finished, read from the frames before the last, or None when they cannot say.

    Asked only when the last frame cannot tell and the camera can see the goal
    (`read_run`; since s59 a hidden goal is the track rules' alone). The marble is where the
    trail is still growing, so the trail's last growth is where the marble stopped:
    finished when at least EARLIER_IN_GOAL_SHARE of the pixels the trail grew in its
    last growing frame lie within IN_GOAL_PX of the goal, and an earlier frame grew it
    outside that circle, so the trail is seen to come into the goal. A marble that
    reaches the goal and rolls back out grows the trail outside the goal after
    (s57-t20's drop_side2_rail), so it is not read finished here. One that rolls back
    along its own trail grows nothing new; that case is the track rules' to refuse
    (`label_run` counts this reading only on a course the checker calls VALID).

    Growth in a drop piece's column (`drop_column`, within HANDOFF_PX) is the marble
    handed on to the CATCH, as `judge_trail` reads a trail ending there, so it never
    counts as arriving. Where the goal is drawn beside a drop piece, its circle holds
    the drop piece's column, and the marble circling the bowl grows the trail inside
    the circle before it reaches the goal (s58-t30: `XM353ZDJNJ` read finished at
    frame 5, the marble still in the funnel). Where the marble rests in the goal is
    drawn there too (s58-t23's three, by eye): on all 13 hidden-goal finishes this
    reading verified before s58-t45, the last growth lies in the column, so they got
    no verdict here.

    One launch pad and one goal only: with several marbles the last growth is one
    marble's. Never a miss: a trail that stops outside the goal here is still no
    verdict, since this reader is used only where the last frame was unclear.
    """
    if len(layout.pads) != 1 or len(layout.goals) != 1 or len(frames) < 2:
        return None
    goal = layout.goals[0]
    point = layout.goal_point(goal)
    columns = [drop_column(cell, h) for cell, h in layout.drops]
    grew = growth(before_png, frames)
    growing = [i for i, px in enumerate(grew) if px]
    if not growing:
        return None
    final = growing[-1]
    inside = sum(
        1 for q in grew[final]
        if math.dist(q, point) <= IN_GOAL_PX
        and all(_segment_px(q, a, b) > HANDOFF_PX for a, b in columns)
    )
    share = inside / len(grew[final])
    came_in = any(
        math.dist(q, point) > IN_GOAL_PX for i in growing[:-1] for q in grew[i]
    )
    if share < EARLIER_IN_GOAL_SHARE or not came_in:
        return None
    return TrailReading(
        True,
        f"earlier frames: the trail came into goal {goal} and stopped growing there"
        f" at frame {final} ({inside} of {len(grew[final])} new pixels in the goal)",
        frame=final,
    )


def read_run(before_png: bytes, frames: Sequence[bytes], course: Course) -> TrailReading:
    """One played run's trail reading: the last frame, and earlier frames where it
    cannot tell (s57-t21).

    A course with no readable layout (`layout_and_hidden` raises) is no verdict.

    Where the camera cannot see the goal, the reading is no verdict marked
    `goal_hidden`, and earlier frames are not asked: only the track rules can pass such
    a course (Colby, s59: "it can only be verified by rules"). Two cases:
    - A goal drawn under the raised part of the route: the last frame cannot tell in
      either direction. On the 13 height boards whose goal is hidden, 8 of 10 finishes
      end outside the goal on screen and all 3 misses end inside it (s57-t21). Earlier
      frames there read a marble dropping through the funnel beside the goal as
      arriving (s58-t30, t45).
    - A goal a level's plate is drawn over (`goals_under_level`), whatever the last
      frame sees. A trail fades where it passes under the plate's frame, so a seen miss
      there is no verdict: `E6YBPSFZ9B` finished and read a miss (s58-t6; Colby's
      option 3, s59). A seen finish there is no verdict too (s59-t30): on synthetic
      frames E6YBPSFZ9B's route with its goal rail turned, a dead end by the rules, read
      a finish, and `label_run` then verified a last-frame finish without asking the
      rules. Since s59-t53 it asks them for every seen finish, and this stays as it was:
      the rules alone pass a goal under a level, as under the raised route.

    Elsewhere, where the last frame is unread, `earlier_frames` may say finished. A
    trail the last frame sees ending outside every goal in clear view stays a miss:
    earlier frames never overrule it. Nor are they asked where the last frame saw a
    trail reach a goal and still could not tell, as at a goal rail reached against the
    way it catches (#81): the marble stops at its foot, inside the goal's circle, so its
    trail grows there too, and earlier frames read the two s54-t7 runs that do this
    (NEJM79WSO7, W8IEN7MG92) as finished (s57-t21).
    """
    try:
        layout, hidden = layout_and_hidden(course)
    except TrailUnreadableError as exc:
        return TrailReading(None, f"trail not read: {exc}")
    reading = judge_trail(before_png, frames[-1], layout)
    if hidden:
        where = f"goal {hidden[0]} is drawn under the raised part of the route"
    elif under := goals_under_level(course):
        where = f"goal {under[0]} is drawn under a level"
    else:
        where = None
    if where is not None:
        return TrailReading(
            None,
            f"{where}, so the last frame cannot tell (it read: {reading.reason})",
            reading.ends,
            goal_hidden=True,
        )
    if reading.finished is None and not any(e.in_goal for e in reading.ends):
        seen = earlier_frames(before_png, frames, layout)
        if seen is not None:
            return TrailReading(True, seen.reason, reading.ends, seen.frame)
    return reading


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


# --- Labels: verified, unverified valid, rejected (s57-t21), not played (s59-t26, t34)


class FinishLabel(StrEnum):
    """What a course is, for handing it out (Colby, s57).

    The track rules outrank seeing the ending; the ending is for verification.
    """

    VERIFIED = "verified"  # its trail is seen to end in the goal, and the rules say VALID
    UNVERIFIED_VALID = "unverified valid"  # rules pass, button active, the reader cannot tell
    # Its play button read pale, its trail is seen to end elsewhere, a check fails, or
    # the run had not ended by the last frame.
    REJECTED = "rejected"
    # It never loaded, no frame came after play, or play never started (the stop square
    # in no frame) with a button not read pale (s59-t26, s59-t34).
    NOT_PLAYED = "not played"


# The labels a course may be handed out under, best first.
HANDED_OUT = (FinishLabel.VERIFIED, FinishLabel.UNVERIFIED_VALID)


@dataclass(frozen=True)
class RunLabel:
    label: FinishLabel
    reason: str
    # What the burst said, kept beside the label and never deciding it: a burst that
    # says finished does not make an unverified course verified.
    burst: str
    # Unverified valid because the camera cannot see the goal: the goal-hidden bucket,
    # which only the track rules can verify, later (Colby, s59). False on every other label.
    goal_hidden: bool = False

    def line(self) -> str:
        return f"{self.label.value} ({self.reason}; {self.burst})"


def label_run(
    trail: TrailReading | None,
    burst: FinishReading,
    *,
    placement: str | None,
    rules: TrackVerdict | None,
) -> RunLabel:
    """One loaded run's label, from its trail reading, play button and track rules.

    In this order. Rejected when the play button read anything but active: the app
    refuses the layout, so play never starts either (s59's step-down boards).
    Not played when play never started (`burst.started` is False: the stop square in
    no frame), whatever the trail and rules say, since nothing was seen to fail.
    Rejected when the run had not ended by the last frame (the burst's other UNJUDGED).
    Rejected when a trail is seen to end outside every goal. Verified when the trail is
    seen to end in a goal, in the last frame or an earlier one (`read_run`), on a course
    the rules call VALID: the camera and the rules must agree (Colby's s59 call 14; before
    s59-t53 a last-frame finish verified with no rules asked). A seen finish the rules do
    not call VALID falls through to the labels below. Otherwise the reader cannot tell,
    and the course is unverified valid only when the graph checker calls it VALID
    (`rules`); without a VALID verdict, or with no button reading, it is rejected. An
    unverified-valid course whose reading is `goal_hidden` carries the mark. The burst
    never decides.
    """
    said = f"burst says {burst.status.value}"
    if placement is not None and placement != "active":
        return RunLabel(FinishLabel.REJECTED, f"play button {placement}", said)
    if not burst.started:
        return RunLabel(FinishLabel.NOT_PLAYED, f"play never started: {burst.reason}", said)
    if burst.status is FinishStatus.UNJUDGED:
        return RunLabel(FinishLabel.REJECTED, f"run not judged: {burst.reason}", said)
    if trail is not None and trail.finished is False:
        return RunLabel(FinishLabel.REJECTED, f"seen to miss: {trail.reason}", said)
    valid = rules is not None and rules.status is TrackStatus.VALID
    if trail is not None and trail.finished is True and valid:
        return RunLabel(FinishLabel.VERIFIED, trail.reason, said)
    why = trail.reason if trail is not None else "no course file given"
    if rules is None:
        return RunLabel(FinishLabel.REJECTED, f"no track rules checked; {why}", said)
    if rules.status is not TrackStatus.VALID:
        return RunLabel(
            FinishLabel.REJECTED, f"rules say {rules.status.value} ({rules.reason}); {why}", said
        )
    if placement is None:
        return RunLabel(FinishLabel.REJECTED, f"play button not read; {why}", said)
    return RunLabel(FinishLabel.UNVERIFIED_VALID, f"cannot tell: {why}", said,
                    goal_hidden=trail is not None and trail.goal_hidden)
