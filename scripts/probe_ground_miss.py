# Path: traxgen/scripts/probe_ground_miss.py
"""Three level courses whose marble drops and then misses on the ground (s59-t79).

    uv run python -m scripts.probe_ground_miss            # each twin, checked
    uv run python -m scripts.probe_ground_miss --upload   # upload those with no code yet
    uv run python -m scripts.probe_ground_miss --judge    # read the twins' played runs

A waiting change to the trail reader (branch s59-t68) hands a launch pad's trail on to the
CATCH's when it ends beside the drop piece's column. No saved run with a trail the reader
calls the CATCH's shows a marble that missed. Each twin here is a course seen to finish
through a drop piece (T4345FD3PA, K2VFHAFPEO, JQAOFUC5K8), built from its uploaded bytes,
with one piece changed: its goal is lifted off the end of the ground track and set down
far from it. The level, its pillars and the ground track are the original's, so the marble
drops and runs the track as it did, then runs off the track's end over the cell where the
goal stood.

The goal is moved, not removed: the reader refuses a course with no goal. So no reader can
call a twin finished unless a trail ends within 45 px of a goal that stands 250 px or more
from every other piece and from the cells the marble runs off over. What a twin can show
is a reader that loses the miss (cannot tell), and how far from the column a real ground
miss ends.

The judge reads every run on disk with `probe_step_turned.read_one`: the burst is printed
last and never decides, and a pale play button reads refused, never missed. It uses only
names main's reader and the fixed one both have, so its output under each can be compared
with `diff`.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import zlib
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, NamedTuple

from PIL import Image

from scripts import probe_step_sample as sample
from scripts import probe_step_turned as turned
from scripts.probe_level_miss import hidden
from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.domain import CellConstructionData, Course
from traxgen.graph import PlacedTile, placed_tiles
from traxgen.heights import tile_heights
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.layout import owning_plate
from traxgen.parser import parse_course
from traxgen.plates import BASEPLATE_LAYER_KINDS
from traxgen.ring_board import TOOLBAR_RECTS, under_toolbar
from traxgen.serializer import serialize_course
from traxgen.track_graph import CATCH_EXIT, TrackStatus, check_course
from traxgen.trail import (
    DROPS,
    GOALS,
    HANDOFF_PX,
    MIN_PIECE_PX,
    _segment_px,
    drop_column,
    piece_point,
    read_run,
    screen_point,
    trail_mask,
)
from traxgen.types import TileKind
from traxgen.validator import Severity, validate

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "ground_miss"
MANIFEST = OUT_DIR / "manifest.json"
MAX_UPLOADS = 3
Cell = tuple[int, int]
# Trail on the piece after the CATCH says the marble dropped and ran the ground track
# (`Seen.ground_px`). The cut is the reader's smallest trail piece, not a fitted figure.
# On the three originals' own runs the count is 558, 146 and 276 px; on OFCZ3TSZ3I, whose
# marble bounced back off its drop piece and never dropped (s58-t15), it is 0.
GROUND_MIN = MIN_PIECE_PX
# A twin's goal stands CLEAR_CELLS or more from each of the first REACH_CELLS cells past the
# end of its track. Not measured boundaries: off a track onto bare plate, a marble's trail
# ran about 1.7 cells on the goal-less switch board Q7AE2SM7MC and about 1.5 out of the
# planted level miss's CATCH (9SJW2ZA42P), each read by eye from one last frame.
REACH_CELLS = 4
CLEAR_CELLS = 3


# --- The three twins --------------------------------------------------------------------------

def ground_goal(course: Course) -> PlacedTile:
    """The course's one goal, which stands on a baseplate."""
    [goal] = [t for t in placed_tiles(course)
              if t.kind in GOALS and t.layer_kind in BASEPLATE_LAYER_KINDS]
    return goal


def move_goal(course: Course, to: HexVector, *, title: str) -> Course:
    """`course` with its goal lifted off its cell and set down on `to`, turned as it was,
    and nothing else changed but the title. The goal is addressed on the plate that owns
    `to`. Every layer that is no baseplate, every rail and every pillar is the same object."""
    was = ground_goal(course)
    plates = [la for la in course.layer_construction_data
              if la.layer_kind in BASEPLATE_LAYER_KINDS]
    owner = owning_plate(tuple(la.world_hex_position for la in plates), to)
    if owner is None:
        raise ValueError(f"no plate owns world cell ({to.y}, {to.x})")
    home = plates[owner[0]].layer_id
    layers = []
    for layer in course.layer_construction_data:
        if layer.layer_kind in BASEPLATE_LAYER_KINDS:
            cells = list(layer.cell_construction_datas)
            if layer.layer_id == was.layer_id:
                [lifted] = [c for c in cells if c.local_hex_position == was.local_pos]
                cells.remove(lifted)
                node = lifted.tree_node_data
            layer = replace(layer, cell_construction_datas=tuple(cells))
        layers.append(layer)
    return replace(
        course,
        # The title travels in the upload, so it names no project.
        meta_data=replace(course.meta_data, title=title),
        layer_construction_data=tuple(
            replace(la, cell_construction_datas=(*la.cell_construction_datas,
                                                 CellConstructionData(owner[1], node)))
            if la.layer_id == home else la for la in layers),
    )


def after_catch(course: Course) -> tuple[TileKind, Cell]:
    """The ground piece the CATCH lets its marble out into, and its cell."""
    [catch] = [t for t in placed_tiles(course) if t.kind is TileKind.CATCH]
    cell = catch.world_pos.neighbor((CATCH_EXIT + catch.hex_rotation) % 6)
    ground = {c: kind for kind, c, h in tile_heights(course) if h == 0}
    return ground[cell.y, cell.x], (cell.y, cell.x)


def run_off(course: Course, cells: int = 2) -> list[HexVector]:
    """The cells past the end of a twin's ground track, in the marble's way: the cell the
    checker's dead end is decided at, then each next one on."""
    at = check_course(course).at
    if at is None:
        return []
    out = [at.cell]
    while len(out) < cells:
        out.append(out[-1].neighbor((at.side + 3) % 6))
    return out


def toolbar_px(cell: HexVector) -> float:
    """How far `cell` is drawn from the toolbar, 0 where it is drawn under it."""
    x, y = screen_point((cell.y, cell.x))
    return min(math.hypot(max(left - x, 0, x - right), max(top - y, 0, y - bottom))
               for left, top, right, bottom in TOOLBAR_RECTS)


@dataclass(frozen=True)
class Twin:
    """One course seen to finish through a drop piece, and where its goal is set down.
    `packed` is the original's uploaded bytes (zlib, then base85), `sha256` their hash as
    its deliver record holds it."""

    name: str
    code: str  # the original's share code
    sha256: str
    goal_to: Cell  # (y, x): three cells or more from every cell the marble runs off over
    packed: str

    def original(self) -> Course:
        data = zlib.decompress(base64.b85decode(self.packed))
        if hashlib.sha256(data).hexdigest() != self.sha256:
            raise ValueError(f"{self.code}: the packed bytes are not the uploaded file's")
        return parse_course(data)

    def build(self) -> tuple[Course, list[str]]:
        """The twin, and why it is no board to play (nothing when it is one): the checker
        must refuse it for a dead end on the cell the goal stood on, it must pass the set
        check, the reader must see its goal (`probe_step_sample.unseen`), and the first
        cell the marble runs off over, and every piece but the CATCH, must be in view."""
        was = self.original()
        course = move_goal(was, HexVector(*self.goal_to), title=f"ground-miss-{self.name}")
        verdict, stood = check_course(course), ground_goal(was).world_pos
        wrong = []
        if verdict.status is TrackStatus.VALID or verdict.at is None or verdict.at.cell != stood:
            wrong.append(f"the checker reads {verdict.status.name} ({verdict.reason}), not a "
                         f"dead end on ({stood.y}, {stood.x}), where the goal stood")
        wrong += [f"set check: {v.rule.name}, {v.message}"
                  for v in validate(course, PRO_VERTICAL_STARTER_SET)
                  if v.severity is Severity.ERROR]
        if (unseen := sample.unseen(course)) is not None:
            wrong.append(unseen)
        wrong += crowded(course)
        to = HexVector(*self.goal_to)
        wrong += [f"the goal stands {to.distance_to(c)} cells from ({c.y}, {c.x}), in the "
                  f"marble's way off the track: under {CLEAR_CELLS}"
                  for c in run_off(course, REACH_CELLS) if to.distance_to(c) < CLEAR_CELLS]
        first = run_off(course)[:1]
        wrong += [f"the marble runs off over ({c.y}, {c.x}), drawn under the toolbar"
                  for c in first if under_toolbar(c)]
        wrong += [f"the marble runs off over ({y}, {x}), drawn under {', '.join(what)}"
                  for (y, x), what in hidden(course, first).items()
                  if (y, x) in {(c.y, c.x) for c in first}]
        return course, wrong


def crowded(course: Course) -> list[str]:
    """`probe_step_turned.crowded`, less the CATCH: on a level it stands under its own drop
    piece, 50 px below it on screen (in JQAOFUC5K8 also 24 px from its launch pad), so that
    guard refuses every level course for it. The pieces a twin is read by are the goal and
    the ground track past the CATCH."""
    return [line for line in turned.crowded(course) if not line.startswith("CATCH ")]


TWINS: tuple[Twin, ...] = (
    Twin(
        "spiral-switch", "T4345FD3PA",
        "9104f4f155db988734969198dd5cfdcb287cbef402b467c96621708c3b426c3e", (4, -4),
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3+aJK){HsoE3;u7_fs>BsMb;{{m_T(SLz73z{4VFaa^p@CG2&@DHjM"
        "?i47^h^B@KNsTa)7hr1A(A)|G=}2r2sM|p77t9cM6xwn*{DX=?-No=9%7?iFi4C?3r0yS*8g4B9g83H|W`CgW"
        "2iXbp3n<KfL&N6<Gyp(y$YBg~Bh2j}001JcM<D",
    ),
    Twin(
        "drop-switch", "K2VFHAFPEO",
        "ade8eb7581ad44f658f64f662d2a7c762d4a4e87d13fa16f626aae76d2f41955", (-1, -2),
        "c-n1H%L>9U5X{4ZcoV;)C(nYvA~Xg;1dE8rer~_PM|DRhFf9%&yGdquX5-u#GpU!Cc6ZC^R5$5(xTdyVzYSjL"
        "l||$JBS{@C?rg@8s4~pK!rnVe-F~7`kfok;Ci))Cs#ki;OmKC*6|)ykAAdg1o5dErPtJvB-OZ2dZ|^YSRN|#@"
        "$~n_B{6KS{4(?x^({l;DWqJs_5Ap}V2M<n58~",
    ),
    Twin(  # its launch pad is drawn over its CATCH, 24 px from the CATCH's point
        "pad-over-catch", "JQAOFUC5K8",
        "847c9bc98d7c2926bca3c940a72d966d89d21f87104b709451a7a8c036bcdcdb", (2, 2),
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3;A(K){HsoE3;u7_fs>BsMb;{{m_TvD47>!$3L`n**vIr0)-qW<fIx"
        "Mgtww0HhlJqN!m*Vk4_z#o|>)BsDLXA$kjKxg1!ab~7QVW5CV^>qWPh8;kiccc(-B2eJcX=Rc@D=}<cvpyD6^"
        "l1pbmsDZf=7ET}l08T$c3I",
    ),
)
assert len(TWINS) <= MAX_UPLOADS  # one upload a course at most, so the cap holds


# --- The manifest, and uploading ---------------------------------------------------------------

def publish(
    held: Sequence[Mapping[str, Any]], upload: Callable[[bytes], str] | None = None,
    save: Callable[[list[dict[str, Any]], dict[str, bytes]], None] = lambda rows, files: None,
) -> tuple[list[dict[str, Any]], dict[str, bytes]]:
    """A row per twin as it builds now, and the bytes of each course file to write. `held`
    is the stored manifest's rows. A twin keeps its stored code while it builds the stored
    bytes. Once it builds others, its stored row and file stand as they are, its row here
    says so under `wrong`, and it is not uploaded again. With `upload`, a twin with no code
    and nothing wrong is uploaded, and `save` is called after each with the rows the
    manifest then holds, so a failed upload loses no earlier code. (As
    `probe_step_turned.publish` since s59-t73.)"""
    manifest = {row["name"]: dict(row) for row in held}
    rows: list[dict[str, Any]] = []
    files: dict[str, bytes] = {}
    for t in TWINS:
        course, wrong = t.build()
        data = serialize_course(course)
        sha = hashlib.sha256(data).hexdigest()
        was = manifest.get(t.name, {})
        code = was.get("code") if was.get("sha256") == sha else None
        stale = bool(was.get("code")) and code is None
        if stale:
            wrong = [*wrong, f"the manifest holds code {was['code']} for other bytes (sha256 "
                             f"{was['sha256']}): that code and {was['file']} are kept, and "
                             "these bytes are not uploaded"]
        goal, verdict = ground_goal(t.original()), check_course(course)
        row: dict[str, Any] = {
            "name": t.name, "code": code, "file": f"{t.name}.course", "sha256": sha,
            "bytes": len(data), "original": t.code, "original_sha256": t.sha256,
            "moved": {"goal": goal.kind.name, "from": [goal.world_pos.y, goal.world_pos.x],
                      "to": list(t.goal_to), "rotation": goal.hex_rotation},
            "checker": verdict.status.value, "checker_reason": verdict.reason,
            "run_off": [[c.y, c.x] for c in run_off(course)], "wrong": wrong,
        }
        rows.append(row)
        if not stale:
            manifest[t.name] = row
            files[row["file"]] = data
    for row in rows:
        if upload is not None and row["code"] is None and not row["wrong"]:
            row["code"] = upload(files[row["file"]])
            save(list(manifest.values()), files)
    return rows, files


def save(rows: list[dict[str, Any]], files: dict[str, bytes]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (OUT_DIR / name).write_bytes(content)
    whole = MANIFEST.with_suffix(".tmp")  # never a half-written manifest
    whole.write_text(json.dumps({"courses": rows}, indent=1))
    whole.replace(MANIFEST)


def report(rows: Sequence[Mapping[str, Any]]) -> list[str]:
    """Each twin: what changed, its checks, the checker's reading, and what the camera
    will see: the goal's new place, where the marble runs off, and the crowding guard."""
    out = []
    for t, row in zip(TWINS, rows, strict=True):
        was, (course, _) = t.original(), t.build()
        moved, goal = row["moved"], piece_point(ground_goal(course).kind, t.goal_to)
        kind, cell = after_catch(course)
        cells = run_off(course)
        away = min((math.dist(goal, screen_point((c.y, c.x))) for c in cells), default=0.0)
        under = sorted(set(turned.crowded(course)) - set(crowded(course)))
        fine = "nothing wrong (checker, set check, goal in view, run-off in view, crowding)"
        out += [
            f"{t.name}: {t.code} with its {moved['goal']} moved from {tuple(moved['from'])} "
            f"to {tuple(moved['to'])}; {row['bytes']} B sha256 {row['sha256']}; "
            f"code {row['code']}",
            f"  board: {'; '.join(row['wrong']) or fine}",
            f"  checker: {row['checker']}, {row['checker_reason']}, decided on "
            f"{tuple(row['run_off'][0]) if cells else None}; the original: "
            f"{check_course(was).status.value}",
            f"  camera: the marble leaves the CATCH into the {kind.name} on {cell}, then runs "
            "off over " + ", then ".join(
                f"({c.y}, {c.x}) {toolbar_px(c):.0f} px from the toolbar" for c in cells)
            + f"; the goal stands {away:.0f} px from the nearest of them",
            f"  camera: {turned.figures(course)}",
            f"  guard: {'; '.join(crowded(course)) or 'passes'}; left out of it, the CATCH "
            f"under the level: {'; '.join(under) or 'none'}",
        ]
    return out


# --- Reading played runs ----------------------------------------------------------------------

class Seen(NamedTuple):
    """One run as the installed reader sees it: a line per trail (its owner, where it ends,
    how far that is from the nearest goal and from the drop piece's column), and the trail
    pixels on the piece after the CATCH, which no reader's naming of trails changes."""
    trails: tuple[str, ...]
    ground_px: int


def look(course: Course, run: Path) -> Seen:
    """The run in folder `run`, last frame against the frame before play."""
    frames = int(json.loads((run / "frames.json").read_text()).get("frames") or 0)
    before = (run / "before.png").read_bytes()
    shots = [(run / f"after_{i:02d}.png").read_bytes() for i in range(frames)]
    [column] = [drop_column(cell, h) for kind, cell, h in tile_heights(course) if kind in DROPS]
    trails = tuple(
        f"{e.pad}: no trail" if e.end is None else
        f"{e.pad}: ends at {e.end}, {e.distance_px} px from goal {e.goal}, "
        f"{_segment_px(e.end, *column):.1f} px from the drop piece's column"
        for e in read_run(before, shots, course).ends)
    at, r = screen_point(after_catch(course)[1]), math.ceil(HANDOFF_PX)
    left, top = int(at[0]) - r, int(at[1]) - r
    side = 2 * r + 1
    mask = trail_mask(Image.open(run / "before.png"),
                      Image.open(run / f"after_{frames - 1:02d}.png"))
    near = mask.crop((left, top, left + side, top + side)).tobytes()
    return Seen(trails, sum(
        1 for i, v in enumerate(near)
        if v and math.dist((left + i % side, top + i // side), at) <= HANDOFF_PX))


# What each declared outcome's line says of the twins that came to it. "-" is no outcome:
# fewer than two plays on disk.
HEADS: Mapping[str, str] = {
    "a": "a white button, a trail on the ground past the CATCH, read missed on every play",
    "b": "read finished on a play: a false finish, no goal stands where the marble can reach",
    "c": "the reader cannot tell, or the trail is lost: the play says nothing",
    "d": "a pale play button, or no trail on the ground past the CATCH: the board did not do "
         "its job",
    "e": "the plays differ: the judge takes no majority; the lead reads the frames",
    "-": "not played twice",
}


def run_outcome(word: str, seen: Seen | None) -> str | None:
    """Which outcome one run supports: a, b, c or d; None where nothing played (it did not
    load, or kept no frame). A finish is b whatever else the run shows. With a white button
    and a trail on screen but none on the ground past the CATCH, the marble did not drop."""
    if word == turned.REFUSED:
        return "d"
    if word == turned.NO_RUN or seen is None:
        return None
    if word == turned.FINISHED:
        return "b"
    drawn = any(not line.endswith(": no trail") for line in seen.trails)
    if drawn and seen.ground_px < GROUND_MIN:
        return "d"
    return "a" if word == turned.MISSED and drawn else "c"


def board_outcome(runs: Sequence[str | None]) -> str:
    """Which declared outcome a twin's plays come to. Fewer than two plays is no outcome.
    A finish on any play is b, so plays that differ cannot hide it; other plays that differ
    are e, and plays alike are that outcome."""
    plays = [r for r in runs if r is not None]
    if "b" in plays:
        return "b"
    if len(plays) < 2:
        return "-"
    return plays[0] if len(set(plays)) == 1 else "e"


def judge(
    rows: Sequence[Mapping[str, Any]], *, frames_root: Path = turned.FRAMES_ROOT,
    read: Callable[[Course, Path], turned.Reading] = turned.read_one,
    look: Callable[[Course, Path], Seen] = look,
) -> list[str]:
    """Per run of each twin: the reader's line, a line per trail, and the trail on the
    ground with the run's outcome. Then a line per twin with its outcome letter, and a line
    per declared outcome naming the twins that came to it."""
    by_name = {row["name"]: row for row in rows}
    out: list[str] = []
    came: dict[str, list[str]] = {key: [] for key in HEADS}
    for t in TWINS:
        row = by_name.get(t.name, {})
        code = row.get("code")
        course, wrong = t.build()
        if hashlib.sha256(serialize_course(course)).hexdigest() != row.get("sha256") or not code:
            wrong = [*wrong, "the manifest holds no code for these bytes"]
        if wrong:  # a board the camera cannot follow is no reading, whatever was played
            out.append(f"{t.name}: no board to read: {'; '.join(wrong)}")
            came["-"].append(t.name)
            continue
        head, letters, said = f"{t.name} {code}", [], []
        for run in turned.runs_of(frames_root / code):
            reading = read(course, run)
            seen = look(course, run) if reading.word in (
                turned.FINISHED, turned.MISSED, turned.CANNOT_TELL) else None
            letter = run_outcome(reading.word, seen)
            letters.append(letter)
            said.append(f"{run.name} {letter or 'no play'}")
            out.append(f"{head} {reading.line}")
            if seen is not None:
                out += [f"{head} [{run.name}] trail {i}: {line}"
                        for i, line in enumerate(seen.trails, 1)]
                out.append(f"{head} [{run.name}] on the ground: {seen.ground_px} px of trail "
                           f"on the {after_catch(course)[0].name} after the CATCH "
                           f"(the marble dropped at {GROUND_MIN} or more) -> ({letter})")
        key = board_outcome(letters)
        came[key].append(head)
        out.append(f"{head}: ({key}) {HEADS[key]}: {', '.join(said) or 'no run on disk'}")
    return out + [f"({key}) {text}: {', '.join(came[key]) or 'none'}"
                  for key, text in HEADS.items()]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true", help="upload each with no code yet")
    parser.add_argument("--judge", action="store_true", help="read the twins' played runs")
    args = parser.parse_args(argv)
    held = json.loads(MANIFEST.read_text())["courses"] if MANIFEST.exists() else []
    if args.judge:
        print("\n".join(judge(held)))
        return 0
    if args.upload:
        from traxgen.uploader import upload_course_with_retry

        rows, _ = publish(held, lambda data: upload_course_with_retry(data)[0], save)
    else:
        rows, _ = publish(held)
    print("\n".join(report(rows)))
    return 2 if any(row["wrong"] for row in rows) else 0  # a board that was refused


if __name__ == "__main__":
    raise SystemExit(main())
