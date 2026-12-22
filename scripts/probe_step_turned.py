# Path: traxgen/scripts/probe_step_turned.py
"""Three step-sample courses turned half round, and the sample's second play (s59-t66).

    uv run python -m scripts.probe_step_turned                  # each turned course, checked
    uv run python -m scripts.probe_step_turned --upload         # upload those with no code yet
    uv run python -m scripts.probe_step_turned --judge turned   # read the turned courses' runs
    uv run python -m scripts.probe_step_turned --judge second   # the sample's two plays compared

The step sample (s59-t60, `scripts.probe_step_sample`) played 36 search courses once. Three
read as misses while the app's finish burst fired: PJ3DLR5LS2, 7JYKF7CBWR and PNDV98O5I7.
s59-t64 inferred that each finished where the camera could not follow, behind a launch pad
raised on stackers, and gave the three courses turned half round as search rows.

Each turned course is built from its original's uploaded bytes by `probe_twins.twin_of`,
and is a board to play only when `Turned.build` finds nothing wrong. Both judges read every
run on disk with `trail.read_run`: the burst is printed last and never decides, and a pale
play button reads refused, never missed.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import zlib
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, NamedTuple

from scripts import probe_step_sample as sample
from scripts.probe_twins import Turn, twin_of
from traxgen.android import DEFAULT_SCREENSHOT_DIR, placement_of
from traxgen.domain import Course
from traxgen.heights import tile_heights
from traxgen.hex import HexVector
from traxgen.parser import parse_course
from traxgen.serializer import serialize_course
from traxgen.track_graph import check_course
from traxgen.trail import GOALS, piece_point, read_run

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "step_turned"
MANIFEST = OUT_DIR / "manifest.json"
FRAMES_ROOT = sample.FRAMES_ROOT
FIRST_NIGHT = Path(DEFAULT_SCREENSHOT_DIR) / "night" / "20261220-023305"  # the first play
MAX_UPLOADS = 3
# One cell's shortest screen step is 62.5 px (`trail.STRETCH_PX`). In the sample's first play
# the two goals the reader lost stood 20.6 and 24.4 px from a raised pad; the nearest read, 51.7.
CLEAR_PX = 62.0


# --- The three courses ---------------------------------------------------------------------

@dataclass(frozen=True)
class Turned:
    """One sample course's half turn. `packed` is the original's uploaded bytes (zlib, then
    base85), `sha256` their hash as the sample's manifest holds it. `tiles` and `rail` are
    s59-t64's row for the turned course: the tests hold that row to the course built here."""

    name: str
    code: str  # the original's share code
    sha256: str
    shift: tuple[int, int]  # the slide after the half turn, (y, x): s59-t64's choice
    tiles: tuple[tuple[str, tuple[int, int], int], ...]
    rail: tuple[int, int, int]
    packed: str

    def original(self) -> Course:
        data = zlib.decompress(base64.b85decode(self.packed))
        if hashlib.sha256(data).hexdigest() != self.sha256:
            raise ValueError(f"{self.code}: the packed bytes are not the uploaded file's")
        return parse_course(data)

    def build(self) -> tuple[Course, list[str]]:
        """The turned course, and why it is no board to play (nothing when it is one): the
        set check, the same course to the checker, the reader's hidden-goal test, `crowded`."""
        turn = Turn(3, HexVector(*self.shift))
        # The title travels in the upload, so it names no project.
        twin = twin_of(self.original(), turn, title=f"step-{self.name}")
        if twin.course is None:
            raise ValueError(f"{self.name}: {'; '.join(twin.illegal)}")
        return twin.course, [*twin.illegal, *twin.unseen, *crowded(twin.course)]


TURNED: tuple[Turned, ...] = (
    Turned(
        "valid-07-turn180", "PJ3DLR5LS2",
        "09758e01846c5ba6cbb884cc525e902e33df5228f9375d4554a722d29cd7c047", (3, -2),
        (("STARTER", (5, -5), 3), ("CANNON", (6, -5), 0), ("CURVE", (7, -5), 2),
         ("CURVE", (8, -6), 4), ("GOAL_BASIN", (5, -6), 3)), (3, 2, 7),
        "c-muNKm{yFY|)aU#ESIPJl*1w)B@eI#GK3&T?6y~K){HuC4~VKumbTvpkihuF_1=f1iJx9HT*?W!v|HvjHKo"
        "dni?jk8dfAVzkzC4u&7}~Qu7Z@4GXH<z-m&F#6Wib0_p*=)6o0|1L;U?4kY!A&~Smd3uIQIZI@jNG+bbIgT#"
        ">ag8%?T0y<R",
    ),
    Turned(
        "valid-20-turn180", "7JYKF7CBWR",
        "f249b2f4aa36e8145f55fb48f785c115ab61d3ca175bc16138f504f2917e0de4", (-2, -1),
        (("STARTER", (-4, 3), 3), ("CURVE", (-3, 3), 5), ("CURVE", (-3, 0), 3),
         ("CURVE", (-4, 1), 4), ("GOAL_RAIL", (-4, 2), 1)), (1, 3, 7),
        "c-muNKm{yFY|)aU#ESIPJl*1w)B@eI#GK3&T_c14K){HuC4~VyNJU~Z1Mx4QW{`T2AxubeAOqPE>;@p!@DEK"
        "56I2Zoni^I#H4JFxfb3#M5*J2tH%v_$l033`=}2r2sQVd_{DE#SBa)enQ2)dH0m6m0U3M@rR;XPdF=RVH005"
        "?DI!*",
    ),
    Turned(
        "invalid-01-turn180", "PNDV98O5I7",
        "abfd1ec1fe0a66fc7af50e0d1fcc67e203d3558530472ea3d3b28b501756b30a", (4, -8),
        (("STARTER", (3, -4), 3), ("THREEWAY", (2, -3), 3), ("CURVE", (1, -3), 1),
         ("CURVE", (3, -5), 4), ("GOAL_BASIN", (2, -5), 3)), (2, 4, 5),
        "c-muNKm{yFZ1Iw!#ESIPJl*1w)B@eiyt2fc%oJS%!~a0Qh^{Gx0Xs-VVlxBrFQ8^tApH+WGa<==3}i*H8-P>"
        ";x<#B=)WGz@025RV3z8a;UCd}|VET~lV#W~=Fg0mNVysB)bR;$h)Q>RpQ&H_=D75XeONIKM8EOwm3|T)2000"
        "6rGav",
    ),
)
assert len(TURNED) <= MAX_UPLOADS  # one upload a course at most, so the cap holds


# --- What the camera can see ----------------------------------------------------------------

class Gap(NamedTuple):
    """How far apart the reader's screen map draws a piece and a higher piece."""
    px: float
    low: str
    goal: bool  # the lower piece is a goal
    high: str


def gaps(course: Course) -> list[Gap]:
    """Every piece that stands lower than another, with the screen distance between their
    points (`trail.piece_point`, where the reader measures a goal from), nearest first."""
    tiles = list(tile_heights(course))
    return sorted(
        Gap(round(math.dist(piece_point(kind, cell, h), piece_point(above, at, top)), 1),
            f"{kind.name} {cell}", kind in GOALS, f"{above.name} {at} {top} up")
        for kind, cell, h in tiles for above, at, top in tiles if top > h)


def crowded(course: Course) -> list[str]:
    """Each lower piece, a goal or not, drawn under CLEAR_PX from a higher piece: the higher
    one may cover it, or the trail into it, and a play there is no reading."""
    return [f"{'goal ' if g.goal else ''}{g.low} is drawn {g.px} px from {g.high}, under "
            f"{CLEAR_PX:.0f}" for g in gaps(course) if g.px < CLEAR_PX]


def figures(course: Course) -> str:
    """The goal's distance to every higher piece, and the nearest other lower piece."""
    every = gaps(course)
    goal = ", ".join(f"{g.high} {g.px} px" for g in every if g.goal) or "no higher piece"
    other = next((f"{g.low}, {g.px} px from {g.high}" for g in every if not g.goal), "none")
    return f"goal to each higher piece: {goal}; nearest other lower piece: {other}"


# --- The manifest, and uploading -------------------------------------------------------------

def publish(
    held: Sequence[Mapping[str, Any]], upload: Callable[[bytes], str] | None = None,
    save: Callable[[list[dict[str, Any]], dict[str, bytes]], None] = lambda rows, files: None,
) -> tuple[list[dict[str, Any]], dict[str, bytes]]:
    """A row per turned course as it builds now, and the bytes of each course file to write.
    `held` is the stored manifest's rows. A course keeps its stored code while it builds the
    stored bytes. Once it builds others, its stored row and file stand as they are, its row
    here says so under `wrong`, and it is not uploaded again. With `upload`, a course with no
    code and nothing wrong is uploaded, and `save` is called after each with the rows the
    manifest then holds, so a failed upload loses no earlier code."""
    # What `save` is handed, by name: `held`, then each row built here that is not stale.
    manifest = {row["name"]: dict(row) for row in held}
    rows: list[dict[str, Any]] = []
    files: dict[str, bytes] = {}
    for t in TURNED:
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
        row: dict[str, Any] = {
            "name": t.name, "code": code, "file": f"{t.name}.course", "sha256": sha,
            "bytes": len(data), "original": t.code, "original_sha256": t.sha256,
            "turn": {"steps": 3, "shift": list(t.shift)},
            "tiles": [[kind, list(cell), rot] for kind, cell, rot in t.tiles],
            "rails": [list(t.rail)], "checker": check_course(course).status.value, "wrong": wrong,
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
    """Each turned course's checks, and the distances for it and for its original."""
    out = []
    for t, row in zip(TURNED, rows, strict=True):
        was, (course, _) = t.original(), t.build()
        fine = "nothing wrong (set check, same course to the checker, goal and lower pieces clear)"
        out += [
            f"{t.name}: {t.code} turned half round, then (0, 0) to {t.shift}; "
            f"{row['bytes']} B sha256 {row['sha256']}; code {row['code']}",
            f"  board: {'; '.join(row['wrong']) or fine}",
            f"  checker: {row['checker']}; the original: {check_course(was).status.value}",
            f"  turned:   {figures(course)}",
            f"  original: {figures(was)}; the guard: {'; '.join(crowded(was)) or 'passes'}",
        ]
    return out


# --- Reading played runs --------------------------------------------------------------------

FINISHED, MISSED, CANNOT_TELL, REFUSED, NO_RUN = (
    "finished", "missed", "cannot tell", "refused", "no run")
RESULTS = frozenset({FINISHED, MISSED, REFUSED})  # a reading that says what the app did
WORDS = {True: FINISHED, False: MISSED, None: CANNOT_TELL}
BUTTONS = {sample.ACTIVE: "white button", sample.PALE: "pale button"}


class Reading(NamedTuple):
    """One played run by the trail reader: the reading, and the line that shows it (the run's
    folder, the play button, each trail's end, and last the burst, which never decides)."""
    word: str
    line: str


def read_one(course: Course, run: Path) -> Reading:
    """The run in folder `run`. A pale button is refused, whatever the frames show; a run that
    did not load or kept no frame is no run; a button neither white nor pale cannot tell."""
    try:
        meta = json.loads((run / "frames.json").read_text())
        frames = int(meta.get("frames") or 0)
        placement = placement_of(meta)
        if placement == sample.PALE:
            word, seen = REFUSED, "no play to read"
        elif "error" in meta or not frames:
            word, seen = NO_RUN, str(meta.get("error", "no frames after play"))
        else:
            shots = [(run / f"after_{i:02d}.png").read_bytes() for i in range(frames)]
            trail = read_run((run / "before.png").read_bytes(), shots, course)
            ends = ", ".join(
                f"{e.pad} has no trail" if e.end is None
                else f"{e.pad} ends {e.distance_px} px from goal {e.goal}" for e in trail.ends)
            word = WORDS[trail.finished] if placement == sample.ACTIVE else CANNOT_TELL
            seen = f"{trail.reason} ({ends})"
    except Exception as exc:  # one unreadable run must not cost the others their lines
        return Reading(NO_RUN, f"[{run.name}] run not read: {type(exc).__name__}: {exc} "
                               f"-> {NO_RUN}")
    return Reading(word, f"[{run.name}] {BUTTONS.get(str(placement), 'button not read')}; "
                         f"trail: {seen}; burst {meta.get('finish')}, "
                         f"{meta.get('finish_sparkles')} sparkles -> {word}")


def runs_of(folder: Path) -> list[Path]:
    """Every played run of one code, as `probe_finish_frames` numbers them: the code's own
    folder, then run_<n> by n. A folder with no frames.json is no run."""
    numbered = sorted(folder.glob("run_*"), key=lambda p: int(p.name.split("_")[1]))
    return [p for p in (folder, *numbered) if (p / "frames.json").exists()]


# --- The judges -----------------------------------------------------------------------------

# What each declared outcome's line says of the turned courses that came to it. (d) was
# declared as "a third play decides", but `turned_outcome` takes no majority, so no play can.
HEADS: Mapping[str, str] = {
    "a": "a white button and a trail read into the goal in both runs: the camera, not a miss",
    "b": "seen to miss in clear view in both runs: goes to Colby with its frames",
    "c": "a pale play button: the turn changed what the app accepts",
    "d": "the runs differ: the judge takes no majority; Colby decides from the frames",
    "f": "no result from two runs: replayed once",
}


def turned_outcome(words: Sequence[str]) -> str:
    """Which declared outcome a turned course's runs come to: a, b, c, d or f. Fewer than
    two runs with a result is f, whatever the one result is."""
    results = [w for w in words if w in RESULTS]
    if len(results) < 2:
        return "f"
    if len(set(results)) > 1:
        return "d"
    return {FINISHED: "a", MISSED: "b", REFUSED: "c"}[results[0]]


def judge_turned(
    rows: Sequence[Mapping[str, Any]], *, frames_root: Path = FRAMES_ROOT,
    read: Callable[[Course, Path], Reading] = read_one,
) -> list[str]:
    """One line per run of each turned course; a line per course saying whether its runs
    ended alike; then a line per declared outcome, naming the courses that came to it."""
    by_name = {row["name"]: row for row in rows}
    out: list[str] = []
    came: dict[str, list[str]] = {key: [] for key in HEADS}
    for t in TURNED:
        row = by_name.get(t.name, {})
        code = row.get("code")
        course, wrong = t.build()
        if hashlib.sha256(serialize_course(course)).hexdigest() != row.get("sha256") or not code:
            wrong = [*wrong, "the manifest holds no code for these bytes"]
        if wrong:  # a goal the camera cannot see is no reading, whatever was played
            out.append(f"{t.name}: no board to read: {'; '.join(wrong)}")
            came["f"].append(t.name)
            continue
        runs = runs_of(frames_root / code)
        readings = [read(course, run) for run in runs]
        out += [f"{t.name} {code} {r.line}" for r in readings]
        key = turned_outcome([r.word for r in readings])
        came[key].append(f"{t.name} {code}")
        alike = {"d": "its runs DIFFER", "f": "fewer than two runs gave a result"}.get(
            key, "its runs ended alike")
        said = ", ".join(f"{run.name} {r.word}" for run, r in zip(runs, readings, strict=True))
        out.append(f"{t.name} {code}: {alike}: {said or 'no run on disk'}")
    return out + [f"({key}) {head}: {', '.join(came[key]) or 'none'}"
                  for key, head in HEADS.items()]


ALIKE, DIFFERENT, NOT_TWICE, NO_RESULT = "ALIKE", "DIFFERENT", "NOT PLAYED TWICE", "CANNOT TELL"


def second_verdict(first: str | None, later: Sequence[str]) -> str:
    """What a sample course's first play and its later runs say together: not played twice
    unless both are on disk, no verdict unless each side gave a result, and alike only when
    every later result is the first play's."""
    if first is None or not later:
        return NOT_TWICE
    results = [w for w in later if w in RESULTS]
    if first not in RESULTS or not results:
        return NO_RESULT
    return ALIKE if all(w == first for w in results) else DIFFERENT


def first_plays(night: Path = FIRST_NIGHT) -> dict[str, str]:
    """Each code's frame folder in the first play, as that night's probe results name it:
    a label under FRAMES_ROOT, the code or code/run_<n>."""
    return {label.split("/")[0]: label
            for results in sorted(night.glob("round_*_probe.json"))
            for label in json.loads(results.read_text())}


def judge_second(
    rows: Sequence[Mapping[str, Any]], first: Mapping[str, str], *,
    out_dir: Path = sample.OUT_DIR, frames_root: Path = FRAMES_ROOT,
    read: Callable[[Course, Path], Reading] = read_one,
) -> list[str]:
    """One line per sample course: its first play and every later run, each read now by
    the trail reader, and what they say together; then the totals."""
    out: list[str] = []
    totals: Counter[str] = Counter()
    firsts: Counter[str] = Counter()
    for row in rows:
        code, head = str(row["code"]), f"{row['name']} {row['code']}"
        data = (out_dir / str(row["file"])).read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            totals[NO_RESULT] += 1
            out.append(f"{head}: the course file is not the manifest's => {NO_RESULT}")
            continue
        course = parse_course(data)
        runs = runs_of(frames_root / code)
        opening = frames_root / first[code] if code in first else None
        was = read(course, opening) if opening in runs else None
        later = [read(course, run) for run in runs if run != opening]
        verdict = second_verdict(None if was is None else was.word, [r.word for r in later])
        totals[verdict] += 1
        firsts[NO_RUN if was is None else was.word] += 1
        plays = ["first: no run on disk" if was is None else f"first {was.line}",
                 *(f"later {r.line}" for r in later)]
        out.append(f"{head}: {' | '.join(plays)} => {verdict}")
    out.append(f"{sum(totals.values())} courses: " + ", ".join(
        f"{totals[v]} {v.lower()}" for v in (ALIKE, DIFFERENT, NOT_TWICE, NO_RESULT)))
    out.append("first plays: " + ", ".join(f"{n} {word}" for word, n in sorted(firsts.items())))
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true", help="upload each with no code yet")
    parser.add_argument("--judge", choices=("turned", "second"))
    args = parser.parse_args(argv)
    held = json.loads(MANIFEST.read_text())["courses"] if MANIFEST.exists() else []
    if args.judge == "turned":
        print("\n".join(judge_turned(held)))
        return 0
    if args.judge == "second":
        drawn = json.loads(sample.MANIFEST.read_text())["courses"]
        print("\n".join(judge_second(drawn, first_plays())))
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
