"""When each marble on a race board finished: one time per route, from its own trail (s58-t18).

    uv run python -m scripts.race_result               # every board in screenshots/race/race.json
    uv run python -m scripts.race_result H37OZRVUQO    # only the boards with these share codes
    uv run python -m scripts.race_result --manifest screenshots/race_search/race_search.json
                                                       # another manifest's boards (s58-t50)

Race mode (vision.md) is three routes whose marbles finish at about the same
time. s58-t9 built the boards (`scripts/probe_race.py`, `race/race.json`). This
reads their played runs (`probe_finish_frames --link --runs 3 <codes>`) and
prints, per board and run, when each route's marble finished and the spread:
the latest finish minus the earliest. Above each board's runs, each route's
time on the run where it was played alone (race.json's `solo_run`), read the
same way.

These are not the stop square's times (`analyze_run_times`, `piece_timing`).
The play button shows the stop square for about 4 to 4.8 s after the marble
has come to rest: on the eight race routes' solo runs the trail reached its
end 0.8 to 2.1 s after the tap, and the stop square ended 5.2 to 6.8 s after it.

**Whose trail.** Each route is a lane on screen: its pieces' screen points in
order (`trail.screen_point`, heights from the course), launch pad first, goal
last. A trail pixel of the last frame (`trail.trail_mask`, in pieces of at
least `trail.MIN_PIECE_PX`) belongs to the lane it lies nearest, and to none
when another lane is within CONTEST_PX of as near. Trails are not followed as
connected pieces, as `trail.read` does: two routes' trails that touch would
join into one.

**When a pixel was drawn.** In the first frame that already shows it as the
last frame does. Not `trail.growth`'s "changed since the frame before": on a
board with several goals the finish burst is one celebration over the whole
board (#66), and a sparkle passing over old trail makes that trail look new
again as it clears. On OGIVHBFRK7's run_2, `trail.growth` puts 914 trail
pixels in frames 5 and 6, after every marble had stopped; this rule puts none.

**When a marble finished.** A lane's trail ends at its pixel farthest along
the lane, counting on past the goal, so a marble that rolls on past its goal
ends outside it. The marble finished in the first frame whose trail already
reached within END_PX of that end, provided the end is within
`trail.IN_GOAL_PX` of the lane's goal and that frame is not the last. The
finish lies between that frame's capture and the one before (the clock's
start, for the first frame): the time printed is the middle, +- half that gap.
The burst is never read.

Trail keeps appearing after the marble has stopped, and it is not growth: the
resting marble covers its trail's end until it vanishes, and a switch's lever
covers trail until the run ends and the lever resets (4STFJHJMMX's solo run:
452 px mid-route first seen in the frame the stop square ended). So the finish
is where the trail's far end stops moving, not where the last new pixel
appeared, as in `trail.earlier_frames`. Not told apart: a marble stopped
against a goal rail's foot (#81), and one that reaches its goal and leaves it
sideways. Race boards hold checker-VALID routes, whose goal rails face the
right way.

**Clock.** frames.json's recorded clock where it has one (`tap_time`,
`frame_times`, s55-t59): times are from the tap. Older runs have none; their
frames' file times are used instead, from before.png, and the output says so,
since the tap is then not known. Frames are never taken as evenly spaced.

A route with no time is "unread" (no trail, or its end reached only in the
last frame) or "outside" (its trail ends outside its goal), with why. A run's
spread needs every route's time.

Path: traxgen/scripts/race_result.py
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import re
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from itertools import pairwise
from pathlib import Path

from PIL import Image, ImageChops

from scripts.analyze_run_times import SCREENS, frame_stamps, is_code, recorded_clock
from traxgen.domain import Course
from traxgen.heights import tile_heights
from traxgen.parser import parse_course
from traxgen.trail import DIFF_MIN, IN_GOAL_PX, pieces, screen_point, trail_mask
from traxgen.types import TileKind

# A trail pixel within this many px of being as near another lane is no lane's.
CONTEST_PX = 12.0
# How close a frame's trail must come to where it finally ends to count as there.
# The resting marble hides its trail's last few px until it vanishes: with the
# marble at rest, trails sat 0-10 px short of their end on the eight race routes'
# solo runs (s55) and on OGIVHBFRK7's run_2, and up to 15.7 px short on its run_1.
# In the frame before a marble came to rest, its trail was 23 px short or more
# (5RQ7ODFG6K's solo run, 23.1 px; every other route 48 px or more). A marble
# creeping its last few px is read as there a frame early, never one late.
END_PX = 20.0

Point = tuple[float, float]
Pixel = tuple[int, int]
Cell = tuple[int, int]
Owned = tuple[int, float, Pixel]  # a lane's pixel: frame drawn, how far along the lane, pixel


@dataclass(frozen=True)
class Lane:
    """One marble's route on screen: its pieces' screen points in order, launch pad first."""

    name: str
    points: tuple[Point, ...]

    @property
    def goal(self) -> Point:
        return self.points[-1]

    def place(self, p: Point) -> tuple[float, float]:
        """`p`'s distance from the lane, and how far along the lane it lies (px).

        The last stretch counts on past the goal, so a trail that runs beyond the
        goal ends farther along than one that stops in it.
        """
        if len(self.points) == 1:
            return math.dist(p, self.goal), 0.0
        best = (math.inf, 0.0)
        walked = 0.0
        stretches = list(pairwise(self.points))
        for i, (a, b) in enumerate(stretches):
            vx, vy = b[0] - a[0], b[1] - a[1]
            span = math.hypot(vx, vy)
            if span == 0:
                continue
            t = ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / (span * span)
            t = max(0.0, t) if i == len(stretches) - 1 else min(1.0, max(0.0, t))
            d = math.dist(p, (a[0] + t * vx, a[1] + t * vy))
            if d < best[0]:
                best = (d, walked + t * span)
            walked += span
        return best


class Outcome(StrEnum):
    FINISHED = "finished"
    OUTSIDE = "outside"  # its trail ends outside its goal
    UNREAD = "unread"    # no trail, or not seen to stop


@dataclass(frozen=True)
class LaneFinish:
    lane: str
    outcome: Outcome
    reason: str
    frame: int | None = None    # the first frame whose trail reached its end; FINISHED only
    time: float | None = None   # middle of the bracket, s from the clock's start
    error: float | None = None  # half the bracket


@dataclass(frozen=True)
class Clock:
    """When each after_NN frame's capture returned, and the start the times count from."""

    times: tuple[float, ...]
    start: float
    source: str  # what `start` is, in words

    def bracket(self, frame: int) -> tuple[float, float]:
        """The finish lies after the previous capture and before this one, s from the start."""
        low = self.start if frame == 0 else self.times[frame - 1]
        return low - self.start, self.times[frame] - self.start


def run_clock(folder: Path, record: dict, frames: int) -> Clock | None:
    """The recorded clock (s55-t59), else the frames' file times, else None."""
    recorded = recorded_clock(record, frames)
    if recorded is not None:
        times, tap = recorded
        return Clock(tuple(times), tap, "from the tap")
    stamps = frame_stamps(folder, frames)
    if stamps is not None:
        return Clock(tuple(stamps), 0.0, "from before.png, by file times (no tap time recorded)")
    return None


def drawn_at(before: Image.Image, frames: Sequence[Image.Image]) -> dict[Pixel, int]:
    """Each trail pixel of the last frame, and the first frame that shows it as the last does."""
    last = frames[-1]
    mask = trail_mask(before, last)
    kept = {p for piece in pieces(mask) for p in piece}
    left = mask.point(lambda v: 255 * v)
    w = before.width
    out: dict[Pixel, int] = {}
    for i, frame in enumerate(frames):
        r, g, b = ImageChops.difference(frame, last).split()
        same = ImageChops.add(ImageChops.add(r, g), b).point(lambda v: 0 if v > DIFF_MIN else 255)
        new = ImageChops.multiply(left, same)
        left = ImageChops.subtract(left, new)
        for m in re.finditer(rb"[^\x00]", new.tobytes()):
            p = (m.start() % w, m.start() // w)
            if p in kept:
                out[p] = i
    return out


def split(drawn: dict[Pixel, int], lanes: Sequence[Lane]) -> dict[str, list[Owned]]:
    """Each lane's pixels as (frame drawn, how far along the lane, pixel)."""
    out: dict[str, list[Owned]] = {lane.name: [] for lane in lanes}
    for p, frame in drawn.items():
        near = sorted((lane.place(p), lane.name) for lane in lanes)
        if len(near) > 1 and near[1][0][0] - near[0][0][0] < CONTEST_PX:
            continue
        (_, along), name = near[0]
        out[name].append((frame, along, p))
    return out


def lane_finish(lane: Lane, mine: Sequence[Owned], frames: int) -> LaneFinish:
    """One lane's reading, by frame, from its pixels."""
    if not mine:
        return LaneFinish(lane.name, Outcome.UNREAD, "no trail on this route")
    _, end_along, end = max(mine, key=lambda m: m[1])
    off = math.dist(end, lane.goal)
    if off > IN_GOAL_PX:
        return LaneFinish(lane.name, Outcome.OUTSIDE, f"its trail ends {off:.0f} px from its goal")
    frame = min(f for f, along, _ in mine if along >= end_along - END_PX)
    if frame == frames - 1:
        return LaneFinish(lane.name, Outcome.UNREAD,
                          "its trail reached its end only in the last frame: not seen to stop")
    return LaneFinish(
        lane.name, Outcome.FINISHED, f"its trail ends {off:.0f} px from its goal", frame
    )


def timed(finish: LaneFinish, clock: Clock | None) -> LaneFinish:
    if finish.frame is None or clock is None:
        return finish
    low, high = clock.bracket(finish.frame)
    return LaneFinish(finish.lane, finish.outcome, finish.reason, finish.frame,
                      round((low + high) / 2, 3), round((high - low) / 2, 3))


def read_frames(before_png: bytes, frames_png: Sequence[bytes], lanes: Sequence[Lane],
                clock: Clock | None = None) -> tuple[LaneFinish, ...]:
    """Each lane's finish from one run's before.png and after_NN.png frames, timed by `clock`."""
    if not frames_png:
        return tuple(LaneFinish(lane.name, Outcome.UNREAD, "no frames") for lane in lanes)
    before = Image.open(io.BytesIO(before_png)).convert("RGB")
    frames = [Image.open(io.BytesIO(b)).convert("RGB") for b in frames_png]
    mine = split(drawn_at(before, frames), lanes)
    return tuple(timed(lane_finish(lane, mine[lane.name], len(frames)), clock) for lane in lanes)


def spread(finishes: Sequence[LaneFinish]) -> tuple[float, float] | None:
    """Latest finish minus earliest, +- the two finishes' half-brackets added; None unless
    every route has a time."""
    times = [(f.time, f.error) for f in finishes if f.time is not None and f.error is not None]
    if not finishes or len(times) < len(finishes):
        return None
    (first, first_error), (last, last_error) = min(times), max(times)
    return round(last - first, 3), round(first_error + last_error, 3)


@dataclass(frozen=True)
class RunResult:
    folder: str
    clock: Clock | None
    finishes: tuple[LaneFinish, ...]
    problem: str | None = None  # why the run has no reading at all


def read_run(folder: Path, lanes: Sequence[Lane], screens: Path = SCREENS) -> RunResult:
    """One saved run of a board: `folder` holds before.png, after_NN.png and frames.json."""
    label = str(folder.relative_to(screens)) if folder.is_relative_to(screens) else str(folder)
    record = json.loads((folder / "frames.json").read_text())
    n = record.get("frames")
    if "error" in record or not isinstance(n, int) or n < 1:
        return RunResult(label, None, (), f"no frames ({record.get('error', 'none saved')})")
    clock = run_clock(folder, record, n)
    shots = [(folder / f"after_{i:02d}.png").read_bytes() for i in range(n)]
    return RunResult(label, clock,
                     read_frames((folder / "before.png").read_bytes(), shots, lanes, clock))


# --- the race boards on disk --------------------------------------------------------

def lanes_for(routes: Sequence[tuple[str, Sequence[tuple[TileKind, Cell]]]],
              course: Course) -> tuple[Lane, ...]:
    """Each (name, pieces in order) route as a lane, pieces raised to their height on `course`."""
    height = {(kind, cell): h for kind, cell, h in tile_heights(course)}
    return tuple(
        Lane(name, tuple(screen_point(cell, height.get((kind, cell), 0)) for kind, cell in tiles))
        for name, tiles in routes
    )


def board_lanes(row: dict, course_bytes: bytes) -> tuple[Lane, ...]:
    """A race.json row's routes as lanes on its board."""
    routes = [(r["name"], [(TileKind[k], (y, x)) for k, (y, x), _ in r["tiles"]])
              for r in row["routes"]]
    return lanes_for(routes, parse_course(course_bytes))


def run_folders(screens: Path) -> dict[str, list[Path]]:
    """Every saved run by share code: a folder named by the code, or a run_<n> folder in one."""
    out: dict[str, list[Path]] = {}
    for path in sorted(screens.rglob("frames.json")):
        folder = path.parent
        code = folder.name if is_code(folder.name) else folder.parent.name
        out.setdefault(code, []).append(folder)
    return out


def _seconds(f: LaneFinish) -> str:
    if f.time is None:
        return f"frame {f.frame}" if f.frame is not None else ""
    return f"{f.time:.2f} +- {f.error:.2f} s (frame {f.frame})"


def solo_finishes(row: dict, lanes: Sequence[Lane], screens: Path) -> list[LaneFinish]:
    """Each route's finish on the run where it was played alone (race.json's `solo_run`),
    read the same way: the time to set a race run's times beside."""
    out = []
    for route, lane in zip(row["routes"], lanes, strict=True):
        folder = screens / route["solo_run"] if route.get("solo_run") else None
        if folder is None or not (folder / "frames.json").is_file():
            out.append(LaneFinish(lane.name, Outcome.UNREAD, "no solo run on disk"))
            continue
        run = read_run(folder, [lane], screens)
        out.append(run.finishes[0] if run.finishes
                   else LaneFinish(lane.name, Outcome.UNREAD, run.problem or "no frames"))
    return out


def report(row: dict, results: Sequence[RunResult],
           solo: Sequence[LaneFinish] = ()) -> list[str]:
    code = row.get("code", "no code")
    lines = [f"{row['name']} {code} ({row.get('kind', '?')}): routes "
             + ", ".join(r["name"] for r in row["routes"])]
    if solo:
        lines.append("  played alone, read the same way: " + "; ".join(
            f"{f.lane} {_seconds(f) or f'{f.outcome.value} ({f.reason})'}" for f in solo))
        s = spread(solo)
        if s is not None:
            lines.append(f"    spread of the solo times {s[0]:.2f} +- {s[1]:.2f} s")
    if not results:
        lines.append(f"  no runs on disk yet; play it with: uv run python -m "
                     f"scripts.probe_finish_frames --link --runs 3 {code}")
    for run in results:
        if run.problem:
            lines.append(f"  {run.folder}: {run.problem}")
            continue
        clock = run.clock.source if run.clock else "no clock: frame numbers only"
        lines.append(f"  {run.folder} (times {clock})")
        for f in run.finishes:
            what = f"{f.outcome.value} {_seconds(f)}".strip()
            lines.append(f"    {f.lane:<11} {what}  [{f.reason}]")
        s = spread(run.finishes)
        if s is not None and s[0] == 0:
            lines.append(f"    spread {s[0]:.2f} +- {s[1]:.2f} s: every marble finished "
                         "between the same two frames")
        elif s is not None:
            order = sorted(run.finishes, key=lambda f: f.time or 0.0)
            lines.append(f"    spread {s[0]:.2f} +- {s[1]:.2f} s; first {order[0].lane}, "
                         f"last {order[-1].lane}")
        else:
            missing = sum(1 for f in run.finishes if f.time is None)
            lines.append(f"    spread: none ({missing} of {len(run.finishes)} routes have no time)")
    return lines


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("codes", nargs="*", help="only these boards (share codes)")
    parser.add_argument("--screens", type=Path, default=SCREENS)
    parser.add_argument("--manifest", type=Path, default=None,
                        help="a manifest of race boards: race.json's rows (default "
                        "<screens>/race/race.json) or scripts.race_search's race_search.json")
    args = parser.parse_args(argv)

    manifest = args.manifest or args.screens / "race" / "race.json"
    if not manifest.is_file():
        print(f"no race manifest at {manifest}; build it with: uv run python -m scripts.probe_race"
              " (race_search.json: uv run python -m scripts.race_search)")
        return 1
    rows = json.loads(manifest.read_text())["rows"]
    if args.codes:
        rows = [r for r in rows if r.get("code") in args.codes]
    saved = run_folders(args.screens)
    for row in rows:
        data = (manifest.parent / row["file"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            print(f"{row['name']}: {row['file']} does not match its sha256 in "
                  f"{manifest.name}; skipped")
            continue
        lanes = board_lanes(row, data)
        results = [read_run(f, lanes, args.screens) for f in saved.get(row.get("code", ""), [])]
        solo = solo_finishes(row, lanes, args.screens)
        print("\n".join(report(row, results, solo)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
