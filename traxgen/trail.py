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

A trail is pixels that changed between the frame before play and the last frame,
split into 8-connected pieces. The launch pad's raised top hides a trail's first
stretch, so a piece belongs to a pad when any of its pixels is within NEAR_PX of
the pad's centre, and its end is its pixel farthest from that centre. Pads less
than about two cells apart can claim each other's trails (s52-t4, ring boards).
"""

from __future__ import annotations

import io
import math
from collections.abc import Sequence
from dataclasses import dataclass

from PIL import Image, ImageChops

from traxgen.android import FinishReading, FinishStatus
from traxgen.domain import Course
from traxgen.graph import course_plate_positions, placed_tiles
from traxgen.hex import HexVector
from traxgen.plates import STANDARD_SQUARE
from traxgen.ring_board import TOOLBAR_RECTS, screen_position
from traxgen.types import TileKind

DIFF_MIN = 60  # summed |RGB| change, before -> last, that counts as trail
MIN_PIECE_PX = 40
NEAR_PX = 140.0
# In-goal cut, fitted on s52-t4's four runs (ends in goals 3-35 px; held in a
# switch one cell short, 60 px). Since then: generated routes 26-37 px (s52-t20,
# s53-t6), GOAL_BASIN 26-32 px from its centre (s52-t19).
IN_GOAL_PX = 45.0

LAUNCH_PADS = frozenset({TileKind.STARTER})
GOALS = frozenset({TileKind.GOAL_RAIL, TileKind.GOAL_BASIN})
# Start and goal pieces whose trail ending has never been seen in a run.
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

    @property
    def in_goal(self) -> bool:
        return self.distance_px is not None and self.distance_px <= IN_GOAL_PX


@dataclass(frozen=True)
class TrailLayout:
    pads: tuple[tuple[str, Cell], ...]
    goals: tuple[Cell, ...]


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


def read(
    before: Image.Image, last: Image.Image, pads: Sequence[tuple[str, Cell]], goals: Sequence[Cell]
) -> list[TrailEnd]:
    """Every trail near each pad, with its end and the nearest goal; `no trail` as end None."""
    found = pieces(trail_mask(before, last))
    goal_px = [(screen_position(HexVector(y=y, x=x)), (y, x)) for y, x in goals]
    out: list[TrailEnd] = []
    for name, (py, px) in pads:
        centre = screen_position(HexVector(y=py, x=px))
        mine = [p for p in found if min(math.dist(q, centre) for q in p) < NEAR_PX]
        if not mine:
            out.append(TrailEnd(name, None, None, None, 0))
            continue
        for piece in mine:
            end = max(piece, key=lambda q: math.dist(q, centre))
            if goal_px:
                d, goal = min((math.dist(end, gp), cell) for gp, cell in goal_px)
                out.append(TrailEnd(name, end, goal, round(d, 1), len(piece)))
            else:
                out.append(TrailEnd(name, end, None, None, len(piece)))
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
    return TrailLayout(pads, goals)


def judge_trail(before_png: bytes, last_png: bytes, layout: TrailLayout) -> TrailReading:
    """Finished when every trail ends in a goal; not finished when any ends elsewhere.

    No trail at all is no verdict, never a miss: a run that left no trail on
    screen (#24) says nothing about where its marble went. A pad with no trail
    beside others that have one is a pad that loaded no marble, which the app
    does where a pad has no valid connection (s52-t19).
    """
    ends = read(
        Image.open(io.BytesIO(before_png)), Image.open(io.BytesIO(last_png)),
        layout.pads, layout.goals,
    )
    seen = [e for e in ends if e.end is not None]
    if not seen:
        return TrailReading(None, "no trail beside any launch pad", tuple(ends))
    out = [e for e in seen if not e.in_goal]
    if out:
        return TrailReading(
            False, f"{len(out)} of {len(seen)} trails end outside a goal", tuple(ends)
        )
    return TrailReading(True, f"{len(seen)} of {len(seen)} trails end in a goal", tuple(ends))


def decide_finish(trail: TrailReading | None, burst: FinishReading) -> tuple[FinishStatus, str]:
    """The finish verdict and where it came from: the trail when it has one, else the burst.

    A burst that is UNJUDGED means the run never played or had not ended, and a
    trail read then would be a run's middle, so that stands whatever the trail says.
    """
    if burst.status is FinishStatus.UNJUDGED:
        return burst.status, f"run not judged: {burst.reason}"
    if trail is not None and trail.finished is not None:
        status = FinishStatus.FINISHED if trail.finished else FinishStatus.NOT_FINISHED
        return status, f"by trail: {trail.reason}"
    why = trail.reason if trail is not None else "no course file given"
    return burst.status, f"by burst, a guess ({why})"
