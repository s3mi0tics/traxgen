# Path: traxgen/scripts/occlusion_census.py
"""How often is a goal drawn under something, and do earlier frames see the marble arrive? (s57-t20)

    uv run python -m scripts.occlusion_census                 # all three tables
    uv run python -m scripts.occlusion_census --no-search     # tables 1 and 2 only
    uv run python -m scripts.occlusion_census --stride 50     # table 3 on every 50th route

Offline: reads frames and course files already on disk, and walks the search. No
device, no upload.

**Hidden.** The trail reader refuses a level course whose goal is drawn within one
cell step (`trail.STRETCH_PX`) of a raised launch pad, a drop piece, or the line
between them (`trail.trail_layout`, s55-t40). This script uses that same yardstick on
everything that stands higher than the goal, and names what it is:

- ``level``: a see-through level's plate (its cells, within half a step,
  `trail.HANDOFF_PX`: inside the plate's outline), or a piece standing on a level;
- ``tower``: a stacker tower's column, or a pillar under a level;
- ``raised piece``: a piece on stackers on the ground;
- ``rail``: a rail's line between its two ends, within half a step (it is thin), and
  only where the line is higher than the goal; never the rail into the goal. With
  the full step, the rail into the piece beside a goal counted (7ZBO4PM4N3,
  YABWZ6MQQL: looked at, s57-t20), so the rail is held to its own cell's width.

A thing counts only when its top stands higher than the goal. Like the reader, it
does not ask which of the two is nearer the camera. The reader's own lines (raised
pad to drop piece) are included, so every goal the reader refuses as hidden is
hidden here too.

**Table 1** reads every judged run on disk with frames and a course file: the
labelled runs `scripts.score_trail_maps` reads, plus every deliver row with frames,
burst-judged ones included. Each run's goals are tested, and the run is listed
with today's trail reader's verdict, its manifest's verdict and the label where
one exists.

**Table 2** looks, for each run in table 1, at every frame before the last for
the marble or the trail's growing head within `trail.IN_GOAL_PX` of the hidden
goal. Both come from differencing consecutive frames:

- *trail head*: pixels that changed since the previous frame, now look as they do
  in the last frame, and are trail in the last frame (`trail.trail_mask`);
- *marble*: pixels that changed since the previous frame and differ from both the
  frame before play and the last frame, in a compact spot of `MARBLE_AREA` pixels
  no wider than `MARBLE_SIDE`, not near-white (a sparkle), in a frame with no
  sparkle burst (`android.new_sparkles`). The marble is glass: it shows as a
  faint, see-through ball, so this finds where it is drawn, not every frame it is in.

Spacing comes only from runs whose frames.json has `frame_times`. The marble's
speed is read from consecutive marble sightings anywhere on the board, and the
spacing that would put a frame inside the goal's radius is `2 * IN_GOAL_PX / speed`.

**Table 3** walks the search with deliver's defaults (`--max-pieces 3`,
`--max-rails 1`) and rails and levels on, keeps the routes the checker and
validator call VALID, and counts, by goal kind and rotation, how many have their
goal hidden and how many the reader refuses.
"""

from __future__ import annotations

import argparse
import io
import json
import math
import re
import statistics
import sys
import time
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from itertools import pairwise
from pathlib import Path

from PIL import Image, ImageChops

from traxgen import trail
from traxgen.android import FINISH_BURST_BOARD, FINISH_SPARKLES_MIN, new_sparkles
from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course
from traxgen.graph import course_plate_positions
from traxgen.heights import TOWER_SMALL, TOWERS, layer_base, node_heights
from traxgen.hex import HexVector
from traxgen.parser import parse_course
from traxgen.plates import BASEPLATE_LAYER_KINDS
from traxgen.types import LayerKind, TileKind

Point = tuple[float, float]
Cell = tuple[int, int]

DELIVER = Path("screenshots/deliver")
# A level's cells around its centre (s52-t7): LARGE_LAYER radius 2, SMALL_LAYER 1.
LEVEL_RADIUS = {LayerKind.LARGE_LAYER: 2, LayerKind.SMALL_LAYER: 1}
# Hiders, in the order a run is named by when several hide one goal.
WHAT = ("level", "tower", "raised piece", "rail")

# The marble spot. Measured by eye on E6YBPSFZ9B after_00 (s57-t20): a glass ball
# about 20 px across, of which differencing keeps the rim and the highlight.
MARBLE_AREA = range(40, 901)
MARBLE_SIDE = 45
MARBLE_MAX_ASPECT = 3.0
MARBLE_MAX_MIN_CHANNEL = 200  # a spot whose pixels are this bright on every channel is a sparkle
MOTION_MIN = 60  # summed |RGB| change between two frames that counts, as trail.DIFF_MIN
# A marble's spot changes hard: a silver or glass ball over the board, 172-254 on
# the spots checked by eye (s57-t20). The app's pastel fireworks (70-90) and a
# piece's coloured glow as the marble passes (103-106) change less.
MARBLE_MIN_CHANGE = 150
# A frame with this many spots is a celebration, not a marble (AE9JFGXT6M after_08:
# 17 faint stars).
CELEBRATION_SPOTS = 4
# Speed pairs two marble sightings at most this many frames apart.
SPEED_FRAMES = 2


# --- Hidden: what stands over a goal -----------------------------------------------


@dataclass(frozen=True)
class Hider:
    """Something drawn on screen along the segment a-b, standing `top` small stackers up."""

    what: str
    a: Point
    b: Point
    reach: float
    top: int
    cells: frozenset[Cell] = frozenset()  # world cells it stands on or ends in
    # A rail's heights at a and b: it counts only where it passes over the goal higher
    # than the goal, read at the point of its line nearest the goal.
    ends: tuple[int, int] | None = None


@dataclass(frozen=True)
class Goal:
    kind: TileKind
    cell: Cell
    rotation: int
    height: int

    @property
    def point(self) -> Point:
        return trail.screen_point(self.cell, self.height)


def goals_of(course: Course) -> list[Goal]:
    """Every goal piece in the course, with its height."""
    return [
        Goal(n.kind, n.world_cell, n.node.construction_data.hex_rotation, n.height)
        for n in node_heights(course)
        if n.kind in trail.GOALS
    ]


def _rail_ends(course: Course) -> list[tuple[Cell, int, Cell, int]]:
    """Each rail as (cell, height, cell, height), where both ends resolve."""
    from traxgen.validator import _rail_end_heights, _resolve_retainer_world_positions

    where = _resolve_retainer_world_positions(course)
    heights = _rail_end_heights(course)
    out = []
    for rail in course.rail_construction_data:
        ends = []
        for e in (rail.exit_1_identifier, rail.exit_2_identifier):
            if e.retainer_id not in where:
                break
            w = where[e.retainer_id] + e.cell_local_hex_pos
            local = e.cell_local_hex_pos
            ends.append(((w.y, w.x), heights.get((e.retainer_id, local.y, local.x), 0)))
        if len(ends) == 2:
            out.append((ends[0][0], ends[0][1], ends[1][0], ends[1][1]))
    return out


def hiders(course: Course) -> list[Hider]:
    """Everything standing above the ground that could be drawn over a goal."""
    step, half = trail.STRETCH_PX, trail.HANDOFF_PX
    out: list[Hider] = []
    raised_pads: list[tuple[Point, str, int, Cell]] = []
    tops: list[tuple[Point, int, Cell]] = []
    for n in node_heights(course):
        cell, h = n.world_cell, n.height
        on_level = n.layer.layer_kind not in BASEPLATE_LAYER_KINDS
        if n.kind in TOWERS:
            a, b = trail.screen_point(cell, h), trail.screen_point(cell, h + TOWER_SMALL)
            out.append(Hider("tower", a, b, step, h + TOWER_SMALL, frozenset({cell})))
            continue
        if h <= 0:
            continue
        p = trail.screen_point(cell, h)
        what = "level" if on_level else "raised piece"
        out.append(Hider(what, p, p, step, h, frozenset({cell})))
        if n.kind in trail.LAUNCH_PADS:
            raised_pads.append((p, what, h, cell))
        if n.kind in trail.DROPS:
            tops.append((p, h, cell))
    # The reader's own lines: each raised pad to each drop piece (trail_layout).
    for p, what, h, cell in raised_pads:
        for q, hq, cq in tops:
            out.append(Hider(what, p, q, step, max(h, hq), frozenset({cell, cq})))
    for layer in course.layer_construction_data:
        r = LEVEL_RADIUS.get(layer.layer_kind)
        if r is None:
            continue
        c, h = layer.world_hex_position, layer_base(layer)
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                v = HexVector(y=c.y + dy, x=c.x + dx)
                if v.distance_to(c) <= r:
                    p = trail.screen_point((v.y, v.x), h)
                    out.append(Hider("level", p, p, half, h, frozenset({(v.y, v.x)})))
    layers = {layer.layer_id: layer for layer in course.layer_construction_data}
    for pillar in course.pillar_construction_data:
        lo, hi = layers.get(pillar.lower_layer_id), layers.get(pillar.upper_layer_id)
        if lo is None or hi is None:
            continue
        w = hi.world_hex_position + pillar.upper_cell_local_position
        cell = (w.y, w.x)
        a = trail.screen_point(cell, layer_base(lo))
        b = trail.screen_point(cell, layer_base(hi))
        out.append(Hider("tower", a, b, step, layer_base(hi), frozenset({cell})))
    for ca, ha, cb, hb in _rail_ends(course):
        a, b = trail.screen_point(ca, ha), trail.screen_point(cb, hb)
        out.append(Hider("rail", a, b, half, max(ha, hb), frozenset({ca, cb}), (ha, hb)))
    return out


def _height_nearest(p: Point, t: Hider) -> float:
    """A rail's height at the point of its line nearest `p`, between its two ends."""
    assert t.ends is not None
    vx, vy = t.b[0] - t.a[0], t.b[1] - t.a[1]
    span = vx * vx + vy * vy
    f = (
        0.0
        if span == 0
        else max(0.0, min(1.0, ((p[0] - t.a[0]) * vx + (p[1] - t.a[1]) * vy) / span))
    )
    return t.ends[0] + f * (t.ends[1] - t.ends[0])


def hidden_by(goal: Goal, things: Iterable[Hider]) -> tuple[str, ...]:
    """What is drawn over `goal`, in WHAT's order; empty when nothing is."""
    found = set()
    for t in things:
        if t.top <= goal.height:
            continue
        if t.what == "rail" and goal.cell in t.cells:
            continue  # the rail into the goal
        if t.what in ("tower", "raised piece") and t.cells == {goal.cell}:
            continue  # what the goal stands on
        if trail._segment_px(goal.point, t.a, t.b) >= t.reach:
            continue
        if t.ends is not None and _height_nearest(goal.point, t) <= goal.height:
            continue  # the rail is low where it passes the goal
        found.add(t.what)
    return tuple(w for w in WHAT if w in found)


def on_standard_square(course: Course) -> bool:
    return course_plate_positions(course) == tuple(sorted(STANDARD_SQUARE))


def reader_refusal(course: Course) -> str | None:
    """The trail reader's reason for refusing the course, or None when it reads it."""
    try:
        trail.trail_layout(course)
    except trail.TrailUnreadableError as exc:
        return str(exc)
    return None


# --- Runs on disk -----------------------------------------------------------------


@dataclass(frozen=True)
class DiskRun:
    code: str
    source: str
    course: Path
    folder: Path
    label: bool | None  # True: finished; None: no label
    manifest: str | None  # the verdict its manifest recorded


def _frame_count(folder: Path) -> int:
    meta = folder / "frames.json"
    if not meta.exists():
        return 0
    return int(json.loads(meta.read_text()).get("frames") or 0)


def disk_runs(deliver: Path = DELIVER) -> list[DiskRun]:
    """Every judged run with frames and a course file on disk, once each."""
    from scripts.score_trail_maps import LEVEL_DELIVER_1, LEVEL_DELIVER_1_CODES, labelled_runs

    verdicts: dict[Path, str] = {}
    rows: list[tuple[str, str, Path, Path]] = []
    for d in sorted(p for p in deliver.glob("*") if p.is_dir()):
        manifest = d / "deliver.json"
        played = d / "played.json"
        if manifest.exists():
            entries = json.loads(manifest.read_text()).get("rows", [])
        elif played.exists():
            entries = json.loads(played.read_text())
        elif d == LEVEL_DELIVER_1:
            entries = [{"code": c, "file": f"{n}.course"} for n, c in LEVEL_DELIVER_1_CODES.items()]
        else:
            entries = []
        for row in entries:
            if not row.get("code") or not row.get("file"):
                continue
            folder = d / row["code"]
            if row.get("verdict"):
                verdicts[folder.resolve()] = f"{row['verdict']} ({row.get('source', '')})"
            rows.append((row["code"], d.name, d / row["file"], folder))
    out: dict[Path, DiskRun] = {}
    for run in labelled_runs():
        folder = run.before.parent
        if _frame_count(folder) and run.course.exists():
            key = folder.resolve()
            out.setdefault(
                key, DiskRun(run.name, run.source, run.course, folder, run.label, verdicts.get(key))
            )
    for code, source, course, folder in rows:
        key = folder.resolve()
        if key not in out and _frame_count(folder) and course.exists():
            out[key] = DiskRun(code, source, course, folder, None, verdicts.get(key))
    return list(out.values())


@dataclass(frozen=True)
class HiddenRun:
    run: DiskRun
    goal: Goal
    by: tuple[str, ...]
    refusal: str | None
    reading: str


def _reading(course: Course, folder: Path, refusal: str | None) -> str:
    if refusal is not None:
        return "refused"
    n = _frame_count(folder)
    r = trail.judge_trail(
        (folder / "before.png").read_bytes(),
        (folder / f"after_{n - 1:02d}.png").read_bytes(),
        trail.trail_layout(course),
    )
    return {True: "finished", False: "not finished", None: "unread"}[r.finished]


@dataclass(frozen=True)
class Census:
    read: int
    off_map: list[DiskRun]
    unparsed: list[DiskRun]
    clear: list[DiskRun]
    hidden: list[HiddenRun]
    # Runs the trail reader itself refuses because a goal is drawn under the raised
    # route (trail_layout); every one should be in `hidden`.
    reader_hidden: list[DiskRun]


def census(runs: Sequence[DiskRun]) -> Census:
    """Table 1: each run's goals tested for something drawn over them."""
    off, bad, clear, hidden, reader_hidden = [], [], [], [], []
    for run in runs:
        try:
            course = parse_course(run.course.read_bytes())
        except Exception:
            bad.append(run)
            continue
        if not isinstance(course, Course) or not on_standard_square(course):
            off.append(run)
            continue
        refusal = reader_refusal(course)
        if refusal is not None and "drawn under" in refusal:
            reader_hidden.append(run)
        things = hiders(course)
        found = [(g, hidden_by(g, things)) for g in goals_of(course)]
        found = [(g, by) for g, by in found if by]
        if not found:
            clear.append(run)
            continue
        reading = _reading(course, run.folder, refusal)
        for g, by in found:
            hidden.append(HiddenRun(run, g, by, refusal, reading))
    return Census(len(runs), off, bad, clear, hidden, reader_hidden)


# --- Earlier frames: the marble and the trail head --------------------------------


@dataclass(frozen=True)
class Spot:
    centre: Point
    area: int
    width: int
    height: int
    change: float = 0.0  # mean summed |RGB| change from the previous frame
    grey: float = 0.0  # mean spread between the brightest and darkest channel in `cur`


def _summed_diff(a: Image.Image, b: Image.Image, t: int) -> Image.Image:
    r, g, bb = ImageChops.difference(a, b).split()
    return ImageChops.add(ImageChops.add(r, g), bb).point(lambda v: 255 if v > t else 0)


def _components(mask: Image.Image, origin: tuple[int, int]) -> list[list[tuple[int, int]]]:
    w = mask.width
    on = {(i % w, i // w) for i in (m.start() for m in re.finditer(b"\xff", mask.tobytes()))}
    out = []
    while on:
        stack = [on.pop()]
        comp = []
        while stack:
            x, y = stack.pop()
            comp.append((x + origin[0], y + origin[1]))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (x + dx, y + dy)
                    if q in on:
                        on.remove(q)
                        stack.append(q)
        out.append(comp)
    return out


def marble_spots(
    prev: Image.Image,
    cur: Image.Image,
    before: Image.Image,
    last: Image.Image,
    box: tuple[int, int, int, int] = FINISH_BURST_BOARD,
) -> list[Spot]:
    """Compact, not-white, hard-changing spots in `cur` that moved since `prev` and are in
    neither the frame before play nor the last frame: where the marble is drawn in `cur`.
    None in a frame with CELEBRATION_SPOTS or more compact spots."""
    c = [im.crop(box).convert("RGB") for im in (prev, cur, before, last)]
    mask = ImageChops.multiply(
        ImageChops.multiply(
            _summed_diff(c[1], c[0], MOTION_MIN), _summed_diff(c[1], c[3], MOTION_MIN)
        ),
        _summed_diff(c[1], c[2], MOTION_MIN),
    )
    cur_px = c[1].load()
    prev_px = c[0].load()
    out = []
    for comp in _components(mask, (box[0], box[1])):
        if len(comp) not in MARBLE_AREA:
            continue
        xs = [p[0] for p in comp]
        ys = [p[1] for p in comp]
        w, h = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
        if max(w, h) > MARBLE_SIDE or max(w, h) > MARBLE_MAX_ASPECT * min(w, h):
            continue
        px = [cur_px[x - box[0], y - box[1]] for x, y in comp]
        before_px = [prev_px[x - box[0], y - box[1]] for x, y in comp]
        bright = sum(min(p) for p in px) / len(px)
        if bright >= MARBLE_MAX_MIN_CHANNEL:
            continue
        change = sum(
            sum(abs(a - b) for a, b in zip(p, q, strict=True))
            for p, q in zip(px, before_px, strict=True)
        ) / len(px)
        grey = sum(max(p) - min(p) for p in px) / len(px)
        out.append(Spot((sum(xs) / len(comp), sum(ys) / len(comp)), len(comp), w, h, change, grey))
    if len(out) >= CELEBRATION_SPOTS:
        return []
    return [s for s in out if s.change >= MARBLE_MIN_CHANGE]


def trail_head_near(
    prev: Image.Image,
    cur: Image.Image,
    before: Image.Image,
    last: Image.Image,
    point: Point,
    radius: float,
) -> Point | None:
    """The trail's new pixels in `cur` nearest `point`, if any lie within `radius`."""
    r = int(radius) + 2
    box = (int(point[0]) - r, int(point[1]) - r, int(point[0]) + r, int(point[1]) + r)
    c = [im.crop(box).convert("RGB") for im in (prev, cur, before, last)]
    still = ImageChops.invert(_summed_diff(c[1], c[3], MOTION_MIN))
    new = ImageChops.multiply(
        ImageChops.multiply(_summed_diff(c[1], c[0], MOTION_MIN), still),
        ImageChops.multiply(
            _summed_diff(c[0], c[3], MOTION_MIN), _summed_diff(c[2], c[3], trail.DIFF_MIN)
        ),
    )
    best = None
    for comp in _components(new, (box[0], box[1])):
        for p in comp:
            d = math.dist(p, point)
            if d <= radius and (best is None or d < best[0]):
                best = (d, p)
    return None if best is None else (float(best[1][0]), float(best[1][1]))


@dataclass(frozen=True)
class Sighting:
    frame: int  # index into after_NN.png
    what: str  # "marble" or "trail head"
    point: Point
    distance: float


@dataclass(frozen=True)
class FrameReading:
    frames: int
    times: tuple[float, ...] | None  # after_NN capture times, from frames.json
    tap: float | None
    burst_frames: tuple[int, ...]
    sightings: tuple[Sighting, ...]  # within the in-goal radius, before the last frame
    marbles: tuple[tuple[int, Spot], ...]  # every marble spot on the board, by frame

    def gap_around(self, i: int) -> tuple[float | None, float | None]:
        """Seconds from the previous capture to frame `i`, and from `i` to the next."""
        if self.times is None:
            return None, None
        prev = self.times[i - 1] if i > 0 else self.tap
        nxt = self.times[i + 1] if i + 1 < len(self.times) else None
        return (
            None if prev is None else round(self.times[i] - prev, 3),
            None if nxt is None else round(nxt - self.times[i], 3),
        )

    def speeds(self) -> list[float]:
        """px/s between successive frames with exactly one marble spot each, at most
        SPEED_FRAMES apart (a spot can drop out for a frame, AE9JFGXT6M after_01)."""
        if self.times is None:
            return []
        by: dict[int, list[Spot]] = {}
        for i, s in self.marbles:
            by.setdefault(i, []).append(s)
        single = [i for i in sorted(by) if len(by[i]) == 1]
        out = []
        for i, j in pairwise(single):
            dt = self.times[j] - self.times[i]
            if j - i <= SPEED_FRAMES and dt > 0:
                out.append(math.dist(by[i][0].centre, by[j][0].centre) / dt)
        return out


def _has_times(folder: Path) -> bool:
    return bool(json.loads((folder / "frames.json").read_text()).get("frame_times"))


def _load(path: Path) -> Image.Image:
    return Image.open(io.BytesIO(path.read_bytes())).convert("RGB")


def read_frames(folder: Path, point: Point, radius: float = trail.IN_GOAL_PX) -> FrameReading:
    """Table 2 for one run: what the frames before the last show near `point`."""
    meta = json.loads((folder / "frames.json").read_text())
    n = int(meta["frames"])
    times = meta.get("frame_times")
    times = tuple(times) if times and len(times) == n else None
    before_b = (folder / "before.png").read_bytes()
    shots_b = [(folder / f"after_{i:02d}.png").read_bytes() for i in range(n)]
    before = Image.open(io.BytesIO(before_b)).convert("RGB")
    shots = [Image.open(io.BytesIO(b)).convert("RGB") for b in shots_b]
    last = shots[-1]
    burst = tuple(
        i for i, b in enumerate(shots_b) if new_sparkles(before_b, b) >= FINISH_SPARKLES_MIN
    )
    sightings: list[Sighting] = []
    marbles: list[tuple[int, Spot]] = []
    for i in range(n - 1):
        prev = before if i == 0 else shots[i - 1]
        if i not in burst:
            for s in marble_spots(prev, shots[i], before, last):
                marbles.append((i, s))
                d = math.dist(s.centre, point)
                if d <= radius:
                    sightings.append(Sighting(i, "marble", s.centre, round(d, 1)))
        head = trail_head_near(prev, shots[i], before, last, point, radius)
        if head is not None:
            sightings.append(Sighting(i, "trail head", head, round(math.dist(head, point), 1)))
    return FrameReading(n, times, meta.get("tap_time"), burst, tuple(sightings), tuple(marbles))


# --- Table 3: the search ------------------------------------------------------------


@dataclass
class SearchShare:
    walked: int = 0
    checked: int = 0
    # Each keyed by (goal kind, goal rotation).
    valid: Counter[tuple[str, int]] = field(default_factory=Counter)
    hidden: Counter[tuple[str, int]] = field(default_factory=Counter)
    refused: Counter[tuple[str, int]] = field(default_factory=Counter)
    by_what: Counter[str] = field(default_factory=Counter)
    # Each keyed by the route's shape: "level", "rails" or "flat".
    shape_valid: Counter[str] = field(default_factory=Counter)
    shape_hidden: Counter[str] = field(default_factory=Counter)
    # Level routes, keyed by the CATCH's rotation.
    catch_valid: Counter[int] = field(default_factory=Counter)
    catch_hidden: Counter[int] = field(default_factory=Counter)


def shape(route) -> str:
    """'level' for a route starting on a level, 'rails' for one with a rail, else 'flat'."""
    return "level" if route.level is not None else "rails" if route.rails else "flat"


def search_share(
    *,
    max_middle: int = 3,
    max_rails: int = 1,
    stride: int = 1,
    routes: Iterable | None = None,
) -> SearchShare:
    """Over every `stride`-th route the search walks (rails and levels on), the VALID
    ones by goal kind and rotation, how many have the goal hidden, and how many the
    trail reader refuses as hidden."""
    from traxgen.__main__ import SETS
    from traxgen.route_search import _candidates, _is_valid, _plates, course_of

    inventory = SETS["vertical-starter"]
    if routes is None:
        routes = _candidates(
            inventory, _plates(STANDARD_SQUARE), max_middle, True, max_rails, 0, True
        )
    out = SearchShare()
    for i, route in enumerate(routes):
        out.walked += 1
        if i % stride:
            continue
        out.checked += 1
        if not _is_valid(route, inventory, STANDARD_SQUARE):
            continue
        kind, _, rotation = route.tiles[-1]
        key = (kind.name, rotation)
        form = shape(route)
        catch = next((r for k, _, r in route.tiles if k is TileKind.CATCH), None)
        out.valid[key] += 1
        out.shape_valid[form] += 1
        if catch is not None and form == "level":
            out.catch_valid[catch] += 1
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        things = hiders(course)
        by = sorted({w for g in goals_of(course) for w in hidden_by(g, things)}, key=WHAT.index)
        if by:
            out.hidden[key] += 1
            out.by_what["+".join(by)] += 1
            out.shape_hidden[form] += 1
            if catch is not None and form == "level":
                out.catch_hidden[catch] += 1
            refusal = reader_refusal(course)
            if refusal and "drawn under" in refusal:
                out.refused[key] += 1
    return out


# --- Printing -----------------------------------------------------------------------


def _verdict(label: bool | None) -> str:
    return {True: "finished", False: "missed", None: "-"}[label]


def print_table1(c: Census) -> None:
    runs = {h.run.folder for h in c.hidden}
    print("TABLE 1: judged runs on disk with a goal drawn under something")
    print(
        f"runs read {c.read} = hidden goal {len(runs)} + clear {len(c.clear)}"
        f" + off the standard square {len(c.off_map)} + unparsed {len(c.unparsed)}"
    )
    missed = [r for r in c.reader_hidden if r.folder not in runs]
    print(
        f"the reader itself refuses {len(c.reader_hidden)} of them as hidden;"
        f" {len(c.reader_hidden) - len(missed)} of those are hidden here"
    )
    by = Counter("+".join(h.by) for h in c.hidden)
    print("goals hidden, by what: " + ", ".join(f"{k} {v}" for k, v in by.most_common()))
    print(f"{'code':<38}{'goal':<24}{'hidden by':<26}{'reader':<14}{'label':<10}manifest")
    for h in c.hidden:
        g = h.goal
        print(
            f"{h.run.code:<38}{f'{g.kind.name}@{g.cell} r{g.rotation}':<24}{'+'.join(h.by):<26}"
            f"{h.reading:<14}{_verdict(h.run.label):<10}{(h.run.manifest or '-')[:50]}"
        )


def pooled_speed(readings: Iterable[FrameReading]) -> float | None:
    """The median marble speed, px/s, over every run's consecutive sightings."""
    speeds = [v for r in readings for v in r.speeds()]
    return statistics.median(speeds) if speeds else None


def print_table2(
    c: Census,
    readings: dict[tuple[Path, Cell], FrameReading],
    every: Sequence[FrameReading] = (),
) -> None:
    """`every`: more runs' readings, for the pooled marble speed only."""
    print()
    print(
        "TABLE 2: do earlier frames show the marble or the trail head within"
        f" {trail.IN_GOAL_PX:.0f} px of the hidden goal?"
    )
    pooled = pooled_speed([*readings.values(), *every])
    pairs = sum(len(r.speeds()) for r in [*readings.values(), *every])
    allspeeds = sorted(v for r in [*readings.values(), *every] for v in r.speeds())
    quart = (
        "-"
        if len(allspeeds) < 4
        else "/".join(f"{v:.0f}" for v in statistics.quantiles(allspeeds, n=4))
    )
    print(
        f"marble speed pooled over {sum(1 for r in every if r.times)} timed runs"
        f" ({pairs} pairs; quartiles {quart} px/s)"
    )
    timed = sum(1 for r in readings.values() if r.times)
    print(
        f"frame times on disk for {timed} of {len(readings)} goals;"
        " marble speed, median over all sightings: "
        + (
            "-"
            if pooled is None
            else f"{pooled:.0f} px/s, so a frame lands inside the"
            f" {2 * trail.IN_GOAL_PX:.0f} px goal circle only if frames come"
            f" {2 * trail.IN_GOAL_PX / pooled:.2f} s apart or closer"
        )
    )
    print(
        f"{'code':<38}{'frames':<8}{'times':<7}{'first marble':<20}{'first trail head':<20}"
        f"{'gap before/after s':<20}{'speed px/s':<12}needed s"
    )
    for h in c.hidden:
        r = readings[(h.run.folder, h.goal.cell)]
        marble = next((s for s in r.sightings if s.what == "marble"), None)
        head = next((s for s in r.sightings if s.what == "trail head"), None)
        first = min(
            (s for s in (marble, head) if s is not None), key=lambda s: s.frame, default=None
        )
        gap = (
            "-"
            if first is None
            else "/".join("?" if v is None else f"{v:.2f}" for v in r.gap_around(first.frame))
        )
        speeds = r.speeds()
        speed = statistics.median(speeds) if speeds else None
        need = "-" if not speed else f"{2 * trail.IN_GOAL_PX / speed:.2f}"
        print(
            f"{h.run.code:<38}{r.frames:<8}{'yes' if r.times else 'no':<7}"
            f"{'-' if marble is None else f'f{marble.frame} at {marble.distance} px':<20}"
            f"{'-' if head is None else f'f{head.frame} at {head.distance} px':<20}"
            f"{gap:<20}{'-' if speed is None else f'{speed:.0f}':<12}{need}"
        )
    caught = sum(
        1
        for h in c.hidden
        if any(s.what == "marble" for s in readings[(h.run.folder, h.goal.cell)].sightings)
    )
    heads = sum(
        1
        for h in c.hidden
        if any(s.what == "trail head" for s in readings[(h.run.folder, h.goal.cell)].sightings)
    )
    print(
        f"marble seen inside the circle before the last frame: {caught} of {len(c.hidden)};"
        f" trail head: {heads} of {len(c.hidden)}"
    )


def _share(part: int, whole: int) -> str:
    return f"{100 * part / whole:5.1f}%" if whole else "    -"


def print_table3(s: SearchShare, stride: int, max_middle: int, max_rails: int) -> None:
    print()
    print(
        f"TABLE 3: the search's VALID routes with the goal hidden (max-pieces {max_middle},"
        f" max-rails {max_rails}, rails and levels on; every {stride} of {s.walked} routes"
        f" walked, {s.checked} checked)"
    )
    total = sum(s.valid.values())
    hid = sum(s.hidden.values())
    print(
        f"VALID {total}, goal hidden {hid} ({_share(hid, total).strip()}),"
        f" reader refuses as hidden {sum(s.refused.values())}"
    )
    print("hidden, by what: " + ", ".join(f"{k} {v}" for k, v in s.by_what.most_common()))
    print(
        "by route shape: "
        + ", ".join(
            f"{f} {h} of {v} ({_share(h, v).strip()})"
            for f in ("flat", "rails", "level")
            for h, v in [(s.shape_hidden[f], s.shape_valid[f])]
        )
    )
    print(
        "level routes by CATCH rotation: "
        + ", ".join(
            f"r{r} {s.catch_hidden[r]} of {s.catch_valid[r]}" for r in sorted(s.catch_valid)
        )
    )
    print(f"{'goal':<16}{'rotation':<10}{'VALID':<10}{'hidden':<10}{'share':<8}refused")
    for key in sorted(s.valid):
        v, h = s.valid[key], s.hidden[key]
        print(f"{key[0]:<16}{key[1]:<10}{v:<10}{h:<10}{_share(h, v)}  {s.refused[key]}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--no-search", action="store_true", help="skip table 3")
    parser.add_argument("--stride", type=int, default=1, help="table 3 checks every Nth route")
    parser.add_argument("--max-pieces", type=int, default=3, help="as deliver's default")
    parser.add_argument("--max-rails", type=int, default=1, help="as deliver's default")
    args = parser.parse_args(argv)
    runs = disk_runs()
    c = census(runs)
    print_table1(c)
    readings = {
        (h.run.folder, h.goal.cell): read_frames(h.run.folder, h.goal.point) for h in c.hidden
    }
    timed = [r for r in runs if _has_times(r.folder)]
    every = [read_frames(r.folder, (0.0, 0.0)) for r in timed]
    print_table2(c, readings, every)
    if not args.no_search:
        t = time.monotonic()
        s = search_share(max_middle=args.max_pieces, max_rails=args.max_rails, stride=args.stride)
        print_table3(s, args.stride, args.max_pieces, args.max_rails)
        print(f"(search took {time.monotonic() - t:.0f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
