# Path: traxgen/scripts/probe_step_sides.py
"""One played course for each open side below a raised launch pad no play has held (s59-t69).

    uv run python -m scripts.probe_step_sides            # the shape table, each pick checked
    uv run python -m scripts.probe_step_sides --upload   # upload the picks with no code yet
    uv run python -m scripts.probe_step_sides --judge    # read the picks' played runs

A launch pad stands above a piece beside one of its ports, no rail joining them, and that
piece's side to the pad takes a marble in. A *shape* is (lower piece, its own side turned to
the pad, the pad's fall onto it). `SHAPES` counts the one-rail search's courses by shape
(one pass of the whole search, s59-t69's report), `PLAYED` names the shapes the step sample
played, and `PICKS` holds one search course for each of the rest.

Written under main's first step rule, which refused such a course at launch, and found the
step from that refusal (s59-t69). Since s59-t71 it reads the step from the course itself
(`step_of`, `keys_of`), so it says the same under the narrowed rule (s59-t70), which reads
a played shape as no connection. The judge reads every run with
`probe_step_turned.read_one`: the burst is printed last and never decides, and a pale play
button reads refused, never missed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from unittest.mock import patch

from PIL import Image

from scripts import probe_step_sample as sample
from scripts import probe_step_turned as turned
from scripts.plan_unknowns import launched, step_shapes
from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course
from traxgen.graph import PlacedTile
from traxgen.heights import tile_heights
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.route_search import course_of
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, TrackVerdict, _Walk, check_course
from traxgen.trail import piece_point, screen_point, trail_mask
from traxgen.validator import ValidationError, validate_strict

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "step_sides"
MANIFEST = OUT_DIR / "manifest.json"
MAX_UPLOADS = 24
# `step_px` counts trail in a disc of STEP_PX round the step's middle; STEP_MIN pixels there
# say a marble went down the step. On the 9 played open-side courses that pass the 62 px
# guard it read 0 in 18 of 18 runs. Under the guard the disc reaches the pad itself:
# EOBV5LC9L8's step is 32 px long and its own trail's start read 45 and 51 (s59-t69).
STEP_PX = 14.0
STEP_MIN = 20
Key = tuple[str, int, int]  # the lower piece, its own side turned to the pad, the pad's fall


# --- Reading a course --------------------------------------------------------------------------

def keys_of(course: Course) -> list[Key]:
    """Each open side below the course's launch pad, as a shape, whatever the rule reads
    there. The side is the lower piece's own: its rotation is taken off, so it is the same
    face however the piece turns."""
    return sorted((s.low.name, s.side, s.fall) for s in step_shapes(course) if s.opens)


def step_of(course: Course) -> tuple[PlacedTile, PlacedTile] | None:
    """The launch pad and the lower piece beside one of its ports, from the course itself
    (`_Walk._pad_above`), whatever the rule reads there; None unless there is exactly one."""
    found = [(pad, low) for walk, pad in launched(course)
             for side in sorted(walk.rules[pad.kind](pad, None, walk.board).exits)
             if walk._pad_above(pad, side, low := walk._across(pad, side)[2])]
    return found[0] if len(found) == 1 else None


def read_as(course: Course, *, steps_down: bool) -> TrackVerdict:
    """The checker with every step below the launch pad read one way, a played shape or not:
    as a join the pad's marble goes down (`steps_down`), or as no connection."""
    accepts, unmeasured = _Walk._accepts, _Walk._unmeasured_step

    def apart(walk: _Walk, tile: Any, side: int) -> bool:
        above = walk._pad_above(tile, side, walk._across(tile, side)[2])
        return not above and accepts(walk, tile, side)

    def level(walk: _Walk, tile: Any, side: int, behind: Any) -> str | None:
        return None if walk._pad_above(tile, side, behind) else unmeasured(walk, tile, side, behind)

    if not steps_down:
        with patch.object(_Walk, "_accepts", apart):
            return check_course(course)
    # A join: the step is no unmeasured one, and with no pad step to turn the marble away
    # `_accepts` asks the lower piece's own rule, as it does for two pieces at one height.
    with patch.object(_Walk, "_unmeasured_step", level), \
            patch.object(_Walk, "_pad_step", lambda *_: None):
        return check_course(course)


def stepping(course: Course) -> str:
    """What the track rules say of a marble that did go down the step."""
    down = read_as(course, steps_down=True)
    said = {TrackStatus.INVALID: "would visibly miss", TrackStatus.VALID: "would finish anyway"}
    return f"{said.get(down.status, 'cannot tell')} ({down.reason})"


# --- The shapes and the picks ------------------------------------------------------------------

@dataclass(frozen=True)
class Pick:
    """One search course for one shape no play has held. `row` is its tiles in walk order,
    each a kind and y,x,rotation, then after the slash the rail: the tile it leaves, its
    direction, its fall."""

    key: Key
    row: str

    @property
    def name(self) -> str:
        low, side, fall = self.key
        return f"{low.lower().replace('_', '-')}-s{side}-f{fall}"

    def fields(self) -> dict[str, Any]:
        """The row as the step sample's manifest holds one."""
        tiles = [[kind, [int(y), int(x)], int(rot)] for kind, y, x, rot in
                 re.findall(r"([A-Z_]+) (-?\d+),(-?\d+),(\d)", self.row)]
        rails = [[int(n) for n in rail] for rail in
                 re.findall(r"/(\d+),(\d+),(-?\d+)", self.row)]
        return {"tiles": tiles, "rails": rails, "level": None, "level_tiles": [0, 1]}

    def build(self) -> tuple[Course, list[str]]:
        """The pick's course, and why it is no board to play (nothing when it is one): it
        holds its shape and no other, it is valid with the step read as no connection, it
        passes the set check, and the camera can follow it (`probe_step_sample.unseen`,
        `probe_step_turned.crowded`). The title travels in the upload and names no project."""
        course = course_of(sample.route_of(self.fields()), plate_offsets=STANDARD_SQUARE,
                           title=f"step-side-{self.name}")
        apart = read_as(course, steps_down=False)
        wrong = []
        if apart.status is not TrackStatus.VALID:
            wrong.append(f"with the step read as no connection it is {apart.status.name}: "
                         f"{apart.reason}")
        if keys_of(course) != [self.key]:
            wrong.append(f"its open sides below the pad are {keys_of(course)}")
        try:
            validate_strict(course, PRO_VERTICAL_STARTER_SET)
        except ValidationError as exc:
            wrong.append(f"set check: {exc}")
        if (unseen := sample.unseen(course)) is not None:
            wrong.append(unseen)
        return course, [*wrong, *turned.crowded(course)]


# Search courses main refuses for each shape: every course of the one-rail search, 14,868.
SHAPES: Mapping[Key, int] = {
    ("CROSS", 1, 2): 494, ("CROSS", 1, 5): 494, ("CROSS", 4, 2): 476,
    ("CROSS", 4, 5): 476, ("CROSS", 5, 2): 500, ("CROSS", 5, 5): 500,
    ("CURVE", 0, 2): 392, ("CURVE", 0, 5): 392, ("CURVE", 2, 2): 1230,
    ("CURVE", 2, 5): 1230, ("CURVE", 3, 2): 1140, ("CURVE", 3, 5): 1140,
    ("CURVE", 4, 2): 750, ("CURVE", 4, 5): 750, ("GOAL_BASIN", 0, 2): 143,
    ("GOAL_BASIN", 0, 5): 143, ("GOAL_BASIN", 2, 2): 140, ("GOAL_BASIN", 2, 5): 140,
    ("GOAL_BASIN", 4, 2): 145, ("GOAL_BASIN", 4, 5): 145, ("SWITCH_LEFT", 0, 2): 250,
    ("SWITCH_LEFT", 0, 5): 250, ("SWITCH_LEFT", 4, 2): 130, ("SWITCH_LEFT", 4, 5): 130,
    ("SWITCH_RIGHT", 0, 2): 242, ("SWITCH_RIGHT", 0, 5): 242, ("SWITCH_RIGHT", 4, 2): 128,
    ("SWITCH_RIGHT", 4, 5): 128, ("THREEWAY", 1, 2): 636, ("THREEWAY", 1, 5): 636,
    ("THREEWAY", 3, 2): 638, ("THREEWAY", 3, 5): 638,
}
# The shapes the step sample's 12 open-side courses hold (s59-t60), each with its code.
PLAYED: Mapping[Key, str] = {
    ("CROSS", 4, 2): "DFSLMAX4OK", ("CROSS", 4, 5): "CAWDCMAF2D", ("CURVE", 2, 2): "FEUOKUC8CP",
    ("CURVE", 2, 5): "PNDV98O5I7", ("GOAL_BASIN", 0, 2): "K4J6Q3VABF",
    ("GOAL_BASIN", 4, 5): "K9ELPIWNHR", ("SWITCH_LEFT", 0, 5): "MOIAY6E52D",
    ("SWITCH_LEFT", 4, 2): "RHU398QGP8", ("SWITCH_RIGHT", 0, 5): "E2EM8FJWG4",
    ("SWITCH_RIGHT", 4, 2): "PBNA56GS3H", ("THREEWAY", 1, 2): "BQ3UQ3ZHB8",
    ("THREEWAY", 3, 5): "EOBV5LC9L8",
}
NO_PICK: Mapping[Key, str] = {
    ("GOAL_BASIN", 2, 2): "all 140 draw the basin 48.9 to 57.7 px from the pad, under the guard",
    ("GOAL_BASIN", 2, 5): "all 140 draw the basin 28.8 to 36.2 px from the pad, under the guard",
}
PICKS: tuple[Pick, ...] = tuple(
    Pick((low, int(side), int(fall)), row)
    for low, side, fall, row in re.findall(r"^([A-Z_]+) (\d) (\d): (.+)$", """
CROSS 1 2: STARTER 0,4,0 CURVE -1,4,3 CURVE -1,3,2 CROSS 1,3,0 GOAL_BASIN 2,3,0 /2,5,2
CROSS 1 5: STARTER 0,4,0 CURVE -1,4,3 CURVE -1,3,2 CROSS 1,3,0 GOAL_BASIN 2,3,0 /2,5,5
CROSS 5 2: STARTER 1,3,0 CURVE 1,4,5 CURVE -1,4,1 CROSS 0,3,0 GOAL_RAIL 1,2,5 /1,2,2
CROSS 5 5: STARTER 1,3,0 CURVE 1,4,5 CURVE -1,4,1 CROSS 0,3,0 GOAL_RAIL 1,2,5 /1,2,5
CURVE 0 2: STARTER 1,-2,0 CURVE 2,-3,4 CURVE 0,-3,2 CURVE 0,-2,5 GOAL_RAIL -1,-2,3 /1,2,2
CURVE 0 5: STARTER 1,-2,0 CURVE 2,-3,4 CURVE 0,-3,2 CURVE 0,-2,5 GOAL_RAIL -1,-2,3 /1,2,5
CURVE 3 2: STARTER 1,-3,0 SWITCH_LEFT 2,-4,1 CURVE 2,-5,3 CURVE 0,-3,2 GOAL_BASIN -1,-3,1 /2,1,2
CURVE 3 5: STARTER 1,-3,0 SWITCH_LEFT 2,-4,1 CURVE 2,-5,3 CURVE 0,-3,2 GOAL_BASIN -1,-3,1 /2,1,5
CURVE 4 2: STARTER 1,-2,0 CURVE 0,-2,1 CURVE 2,-4,3 CURVE 2,-3,3 GOAL_BASIN 3,-3,0 /1,4,2
CURVE 4 5: STARTER 1,-2,0 CURVE 0,-2,1 CURVE 2,-4,3 CURVE 2,-3,3 GOAL_BASIN 3,-3,0 /1,4,5
GOAL_BASIN 0 5: STARTER 0,5,0 CURVE -1,5,1 CURVE 1,3,3 GOAL_BASIN 1,4,1 /1,4,5
GOAL_BASIN 4 2: STARTER 1,3,0 CURVE 2,2,4 CURVE 0,2,2 GOAL_BASIN 0,3,1 /1,2,2
SWITCH_LEFT 0 2: STARTER 0,3,0 CURVE -1,3,1 CURVE 1,1,3 SWITCH_LEFT 1,2,1 GOAL_RAIL 2,2,0 /1,4,2
SWITCH_LEFT 4 5: STARTER 1,3,0 CURVE 1,4,5 CURVE -1,4,1 SWITCH_LEFT 0,3,1 GOAL_BASIN 0,2,0 /1,2,5
SWITCH_RIGHT 0 2: STARTER 0,1,0 CURVE 0,2,0 CURVE 2,0,4 SWITCH_RIGHT 1,0,1 GOAL_RAIL 1,-1,4 /1,4,2
SWITCH_RIGHT 4 5: STARTER 1,4,0 CURVE 2,3,4 CURVE 0,3,2 SWITCH_RIGHT 0,4,1 GOAL_RAIL -1,5,2 /1,2,5
THREEWAY 1 5: STARTER 0,4,0 CURVE 0,5,0 CURVE 2,3,4 THREEWAY 1,3,0 GOAL_RAIL 0,3,3 /1,4,5
THREEWAY 3 2: STARTER 1,4,0 CURVE 1,5,5 CURVE -1,5,1 THREEWAY 0,4,2 GOAL_BASIN 1,3,1 /1,2,2
""", re.M))
assert len(PICKS) <= MAX_UPLOADS  # one upload a pick at most, so the cap holds


# --- The manifest, and uploading ---------------------------------------------------------------

def publish(
    known: Mapping[str, str], upload: Callable[[bytes], str] | None = None,
    save: Callable[[list[dict[str, Any]], dict[str, bytes]], None] = lambda rows, files: None,
) -> tuple[list[dict[str, Any]], dict[str, bytes]]:
    """A manifest row per pick, and each course file's bytes. A course whose bytes `known`
    has a code for keeps it; with `upload`, one with no code and nothing wrong is uploaded,
    and `save` is called after each, so a failed upload loses no earlier code."""
    rows: list[dict[str, Any]] = []
    files: dict[str, bytes] = {}
    for pick in PICKS:
        course, wrong = pick.build()
        data = serialize_course(course)
        sha = hashlib.sha256(data).hexdigest()
        files[f"{pick.name}.course"] = data
        rows.append({
            "name": pick.name, "code": known.get(sha), "file": f"{pick.name}.course",
            "sha256": sha, "bytes": len(data), "shape": list(pick.key), **pick.fields(),
            "checker": check_course(course).reason,
            "stepping": stepping(course), "wrong": wrong,
        })
    for row in rows:
        if upload is not None and row["code"] is None and not row["wrong"]:
            row["code"] = upload(files[row["file"]])
            save(rows, files)
    return rows, files


def save(rows: list[dict[str, Any]], files: dict[str, bytes]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (OUT_DIR / name).write_bytes(content)
    whole = MANIFEST.with_suffix(".tmp")  # never a half-written manifest
    whole.write_text(json.dumps({"courses": rows}, indent=1))
    whole.replace(MANIFEST)


def shape_word(key: Key) -> str:
    return f"{key[0]} side {key[1]}, fall {key[2]}"


def table(rows: Sequence[Mapping[str, Any]], said: Mapping[str, str] | None = None) -> list[str]:
    """One line per shape: its search courses, and the play that holds it: the sample's, a
    pick here (with what `said` says of it, or its offline checks), or none and why."""
    by_shape = {tuple(row["shape"]): row for row in rows}
    out = []
    for key, courses in sorted(SHAPES.items()):
        head = f"{shape_word(key)}: {courses} search courses; "
        row = by_shape.get(key)
        if key in PLAYED:
            out.append(f"{head}played before, {PLAYED[key]}")
        elif row is None:
            out.append(f"{head}no pick: {NO_PICK.get(key, 'not picked')}")
        elif said is not None:
            out.append(f"{head}pick {row['name']} {row['code']}: {said[row['name']]}")
        else:
            checks = "; ".join(row["wrong"]) or "nothing wrong"
            out.append(f"{head}pick {row['name']} {row['code']}; a marble down the step "
                       f"{row['stepping']}; board: {checks}")
    return out


# --- The judge -----------------------------------------------------------------------------------

def step_px(course: Course, run: Path) -> int:
    """Trail pixels on the step itself: within STEP_PX of the middle of the screen line from
    the pad's point to the point of the lower piece beside it. A marble that went down the
    step is drawn there. The reader cannot count it: two trails from one pad join into one."""
    step = step_of(course)
    if step is None:
        return 0
    heights = {cell: (kind, h) for kind, cell, h in tile_heights(course)}
    pad, low = ((tile.world_pos.y, tile.world_pos.x) for tile in step)
    (ax, ay) = screen_point(pad, heights[pad][1])
    (bx, by) = piece_point(heights[low][0], low, heights[low][1])
    mx, my = (ax + bx) / 2, (ay + by) / 2
    frames = int(json.loads((run / "frames.json").read_text()).get("frames") or 0)
    if not frames:
        return 0
    mask = trail_mask(Image.open(run / "before.png"),
                      Image.open(run / f"after_{frames - 1:02d}.png"))
    r = math.ceil(STEP_PX)
    box = (int(mx) - r, int(my) - r, int(mx) + r + 1, int(my) + r + 1)
    side = box[2] - box[0]
    return sum(1 for i, v in enumerate(mask.crop(box).tobytes())
               if v and math.dist((box[0] + i % side, box[1] + i // side), (mx, my)) <= STEP_PX)


# What each declared outcome's line says of the picks that came to it.
HEADS: Mapping[str, str] = {
    "a": "a white button and one trail read into the goal in both runs: no marble down the step",
    "b": "a pale play button: the app refuses that layout",
    "c": "a trail ending outside a goal, two trails, or trail on the step: goes to Colby",
    "d": "the two runs differ: the lead reads the frames and plays it a third time",
    "f": "no result from two runs: replayed once",
}
SAID: Mapping[str, str] = {
    "a": "played as the rule says", "b": "refused", "c": "missed, or a marble down the step",
    "d": "its runs differ", "f": "no result",
}


def run_outcome(word: str, trails: int, on_step: int) -> str | None:
    """Which outcome one run supports: a, b or c; None where it gave no result. Two trails
    from the one pad, or trail on the step, is c even where the reader read a finish."""
    if word == turned.REFUSED:
        return "b"
    if word not in (turned.FINISHED, turned.MISSED):
        return None
    return "c" if word == turned.MISSED or trails > 1 or on_step >= STEP_MIN else "a"


def pick_outcome(runs: Sequence[str | None]) -> str:
    """Which declared outcome a pick's runs come to: fewer than two results is f, results
    that differ are d, and two alike are that outcome."""
    results = [r for r in runs if r is not None]
    if len(results) < 2:
        return "f"
    return results[0] if len(set(results)) == 1 else "d"


def judge(
    rows: Sequence[Mapping[str, Any]], *, frames_root: Path = turned.FRAMES_ROOT,
    read: Callable[[Course, Path], turned.Reading] = turned.read_one,
    on_step: Callable[[Course, Path], int] = step_px,
) -> list[str]:
    """One line per run of each pick, with the trails the reader found and the trail on the
    step; a line per pick saying whether its runs ended alike; a line per declared outcome;
    then a line per shape."""
    by_name = {row["name"]: row for row in rows}
    out: list[str] = []
    came: dict[str, list[str]] = {key: [] for key in HEADS}
    said: dict[str, str] = {}
    for pick in PICKS:
        row = by_name.get(pick.name, {})
        code = row.get("code")
        course, wrong = pick.build()
        if hashlib.sha256(serialize_course(course)).hexdigest() != row.get("sha256") or not code:
            wrong = [*wrong, "the manifest holds no code for these bytes"]
        if wrong:  # a board the camera cannot follow is no reading, whatever was played
            out.append(f"{pick.name}: no board to read: {'; '.join(wrong)}")
            came["f"].append(pick.name)
            said[pick.name] = SAID["f"]
            continue
        outcomes, words = [], []
        for run in turned.runs_of(frames_root / code):
            reading = read(course, run)
            trails = reading.line.count(" px from goal ")
            stepped = on_step(course, run) if reading.word in turned.RESULTS else 0
            outcomes.append(run_outcome(reading.word, trails, stepped))
            words.append(f"{run.name} {reading.word}" + (f", {trails} trails" * (trails > 1))
                         + (", trail on the step" * (stepped >= STEP_MIN)))
            out.append(f"{pick.name} {code} {trails} trail(s), {stepped} px on the step: "
                       f"{reading.line}")
        key = pick_outcome(outcomes)
        came[key].append(f"{pick.name} {code}")
        said[pick.name] = SAID[key]
        alike = {"d": "its runs DIFFER", "f": "fewer than two runs gave a result"}.get(
            key, "its runs ended alike")
        out.append(f"{pick.name} {code}: {alike}: {', '.join(words) or 'no run on disk'}")
    out += [f"({key}) {head}: {', '.join(came[key]) or 'none'}" for key, head in HEADS.items()]
    return out + table(rows, said)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true", help="upload each with no code yet")
    parser.add_argument("--judge", action="store_true", help="read the picks' played runs")
    args = parser.parse_args(argv)
    held = json.loads(MANIFEST.read_text())["courses"] if MANIFEST.exists() else []
    if args.judge:
        print("\n".join(judge(held)))
        return 0
    known = {row["sha256"]: row["code"] for row in held if row["code"]}
    if args.upload:
        from traxgen.uploader import upload_course_with_retry

        rows, files = publish(known, lambda data: upload_course_with_retry(data)[0], save)
        save(rows, files)
    else:
        rows, _ = publish(known)
    print("\n".join(table(rows)))
    return 2 if any(row["wrong"] for row in rows) else 0  # a pick that was refused


if __name__ == "__main__":
    raise SystemExit(main())
