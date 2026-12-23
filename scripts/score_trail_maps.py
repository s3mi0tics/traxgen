"""Score every labelled run on disk under two cell-to-screen maps (s56-t1).

`ring_board.STANDARD_SQUARE_SCREEN` decides where the trail reader looks for each
launch pad and goal rail; a GOAL_BASIN is read where it is drawn under either map
(`trail.piece_point`, s59-t39). This reads every run whose frames and course file are on
disk under each map in turn and prints, per run, the verdict and the distance of
each trail end from its goal, then a summary: verdict flips, and the distance
ranges of finished and missed ends. Offline: no device, no upload.

    uv run python -m scripts.score_trail_maps [--rows]

s56-t1's finding: the piece-centre map tightens every end on these runs, but
it does not ship. Two spiral finishes outside this script's sources (deliver rows
judged by burst) end 33.3-33.8 px from a goal rail, against a turned-rail miss at
33.7, so no single radius separates them: a goal rail's drawn centre moves with
its rotation (s55-t62). The suite's level and spiral tests catch it.

s57-t1: those runs are in this script's sources now, and it shows the four flips
itself. A goal point per (kind, rotation) does not separate them either
(`scripts/measure_goal_points.py`): the two spiral finishes end on the far side of
their goal from every other finish at that rotation, where a transparent level
hides the rest of the trail.

Sources, each with the label the suite already holds it to:
  - s54-t7's labelled set (`screenshots/trail_cases/s54t7_dataset.json`);
  - the suite's level and spiral runs (`tests/test_trail.py`: s55-t26/t28's height
    boards, and s55-t32, t37, t53 and t64's deliver runs), with the suite's labels.
    s56-t1's swap passed this script and failed the suite on these runs (#93);
  - every other `screenshots/deliver/*/deliver.json` row with a run on disk judged
    by trail, labelled by its manifest's verdict (a weaker label: the trail's own,
    from the old map). Where the suite labels a run too, the suite's label wins:
    s55-t53's WRHWR4OWJN and 5G54M37F4X read not finished by trail before s55-t60
    and finished by burst, and the suite holds them finished (s57-t1).
"""

from __future__ import annotations

import argparse
import importlib
import json
import math
import statistics
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

from traxgen import ring_board
from traxgen.parser import parse_course
from traxgen.trail import piece_point
from traxgen.types import TileKind

Affine = tuple[tuple[float, float, float], tuple[float, float, float]]


@dataclass(frozen=True)
class ReaderMap:
    """A cell-to-screen map with the two reader constants measured against it."""

    affine: Affine
    in_goal_px: float
    raise_px: tuple[float, float]


def _basin_map() -> Affine:
    """The affine map `trail.piece_point` places a ground-level GOAL_BASIN by."""
    o, y, x = (piece_point(TileKind.GOAL_BASIN, c) for c in ((0, 0), (1, 0), (0, 1)))
    return ((y[0] - o[0], x[0] - o[0], o[0]), (y[1] - o[1], x[1] - o[1], o[1]))


# The ring-centroid map fitted in s46-t3 (D100), the one the reader ships. Since s59-t39
# both maps place a basin where it is drawn (`trail.piece_point`); they differ on every
# other piece.
RING_CENTROID = ReaderMap(
    ((-82.95, 17.67, 1281.57), (-39.73, -59.91, 540.39)), 45.0, (-0.66, -7.15)
)
# Every piece where a basin is drawn: s55-t54's basin calibration square (RMS 0.74 px);
# s55-t66's goal-rail square has the same shape within 1.0 px at every calibration cell.
PIECE_CENTRE = ReaderMap(_basin_map(), 28.0, (0.07, -6.82))

# The repo's root. The paths below are relative to it, and every read joins them to a
# root, never to the working directory: run from another folder they matched nothing,
# and the script found no labelled runs without saying so (s59-t4, s59-t76). They stay
# relative because `occlusion_census.disk_runs` compares LEVEL_DELIVER_1 with a folder
# under its own relative DELIVER.
ROOT = Path(__file__).resolve().parents[1]

DATASET = Path("screenshots/trail_cases/s54t7_dataset.json")
DELIVER = Path("screenshots/deliver")
# The suite's level and spiral sets (tests/test_trail.py), named here again because
# a script does not import from tests/.
HEIGHT_CASES = Path("screenshots/height_pieces/cases.json")
FINISH_FRAMES = Path("screenshots/finish_frames")
LEVEL_DELIVER_1 = DELIVER / "20261201-025512"  # s55-t32, which wrote no manifest
LEVEL_DELIVER_1_CODES = {
    "c1": "FTYBCZW3HO",
    "c2": "NLMMMXSPWR",
    "c3": "FEQPDCR5RO",
    "c4": "DTSNF9C6FW",
}
# s55-t37, t53 and t64: the suite holds every row finished.
LEVEL_DELIVERS = tuple(
    DELIVER / n for n in ("20261201-035839", "20261201-055747", "20261201-062425")
)


@dataclass(frozen=True)
class Run:
    name: str
    source: str
    course: Path
    before: Path
    last: Path
    label: bool  # True: finished


@dataclass(frozen=True)
class Score:
    run: Run
    finished: bool | None
    distances: tuple[float, ...]  # every trail end that reached a goal's reach


def _last_frame(folder: Path) -> Path | None:
    meta = folder / "frames.json"
    if not meta.exists():
        return None
    n = json.loads(meta.read_text()).get("frames")
    return folder / f"after_{n - 1:02d}.png" if n else None


def _newest(folder: Path) -> Path:
    runs = [p for p in folder.glob("run_*") if p.is_dir()]
    return max(runs, key=lambda p: int(p.name[4:])) if runs else folder


def suite_runs(root: Path = ROOT) -> Iterator[Run]:
    """The suite's level and spiral runs on disk under `root`, with the suite's labels."""
    height_cases, level_1 = root / HEIGHT_CASES, root / LEVEL_DELIVER_1
    if height_cases.exists():
        for case in json.loads(height_cases.read_text()):
            if case["name"].startswith("cannon"):
                continue
            folder = _newest(root / FINISH_FRAMES / case["code"])
            last = _last_frame(folder)
            if last is not None and last.exists():
                yield Run(
                    case["name"],
                    "height_pieces",
                    height_cases.parent / case["file"],
                    folder / "before.png",
                    last,
                    not case["name"].endswith("_rail"),
                )
    for name, code in LEVEL_DELIVER_1_CODES.items():
        folder = level_1 / code
        last = _last_frame(folder)
        if last is not None and last.exists():
            yield Run(
                code,
                level_1.name,
                level_1 / f"{name}.course",
                folder / "before.png",
                last,
                True,
            )
    for d in (root / p for p in LEVEL_DELIVERS):
        if not (d / "deliver.json").exists():
            continue
        for row in json.loads((d / "deliver.json").read_text())["rows"]:
            folder = d / row["code"]
            last = _last_frame(folder)
            if last is not None and last.exists():
                yield Run(row["code"], d.name, d / row["file"], folder / "before.png", last, True)


def labelled_runs(root: Path = ROOT) -> Iterator[Run]:
    """Every labelled run on disk under `root`, once each, whatever the working directory;
    the suite's label wins over a manifest's."""
    seen: set[tuple[Path, Path]] = set()
    for run in [*suite_runs(root), *_dataset_and_deliver(root)]:
        key = (run.before.resolve(), run.last.resolve())
        if key not in seen:
            seen.add(key)
            yield run


def _dataset_and_deliver(root: Path) -> Iterator[Run]:
    dataset = root / DATASET
    if dataset.exists():
        for e in json.loads(dataset.read_text()):
            if Path(e["last"]).exists():
                label = all(p["truth"] == "finished" for p in e["pads"])
                yield Run(
                    e["code"],
                    "s54-t7",
                    Path(e["course_path"]),
                    Path(e["before"]),
                    Path(e["last"]),
                    label,
                )
    for manifest in sorted((root / DELIVER).glob("*/deliver.json")):
        for row in json.loads(manifest.read_text())["rows"]:
            folder = manifest.parent / row["code"]
            last = _last_frame(folder)
            verdict, source = row.get("verdict"), str(row.get("source", ""))
            if last is None or not last.exists() or not source.startswith("by trail"):
                continue
            yield Run(
                row["code"],
                manifest.parent.name,
                manifest.parent / row["file"],
                folder / "before.png",
                last,
                verdict == "finished",
            )


@contextmanager
def use_map(m: ReaderMap) -> Iterator[ModuleType]:
    """Point the trail reader at `m` for the length of a `with`; yields `traxgen.trail`.

    The reader takes its map and cuts from module values, and works its cell step out
    from the map as it is imported, so this reloads it under `m`. A reload gives the
    module new classes and enum members. On the way out every name the module held is
    put back, the same objects, and `ring_board.STANDARD_SQUARE_SCREEN` with them, so
    whatever reads a trail afterwards is graded by the reader as it was (s59-t80: nothing
    put it back, and a later reading in the same process came from the changed reader).
    """
    import traxgen.trail as trail

    held, held_map = dict(vars(trail)), ring_board.STANDARD_SQUARE_SCREEN
    ring_board.STANDARD_SQUARE_SCREEN = m.affine
    try:
        importlib.reload(trail)
        trail.IN_GOAL_PX = m.in_goal_px
        trail.RAISE_PX = m.raise_px
        up = math.hypot(*m.raise_px)
        trail.COLUMN_PX = (
            m.raise_px[0] / up * trail.STRETCH_PX,
            m.raise_px[1] / up * trail.STRETCH_PX,
        )
        yield trail
    finally:
        names = vars(trail)
        for name in names.keys() - held.keys():
            del names[name]
        names.update(held)
        ring_board.STANDARD_SQUARE_SCREEN = held_map


def score(runs: Sequence[Run], m: ReaderMap) -> list[Score]:
    out = []
    with use_map(m) as trail:
        for run in runs:
            try:
                layout = trail.trail_layout(parse_course(run.course.read_bytes()))
                reading = trail.judge_trail(run.before.read_bytes(), run.last.read_bytes(), layout)
            except trail.TrailUnreadableError:
                out.append(Score(run, None, ()))
                continue
            dists = tuple(e.distance_px for e in reading.ends if e.distance_px is not None)
            out.append(Score(run, reading.finished, dists))
    return out


def summary(scores: Sequence[Score]) -> dict[str, object]:
    """Distance ranges by label, and the count of false finishes."""
    fin = [min(s.distances) for s in scores if s.run.label and s.finished and s.distances]
    miss = [min(s.distances) for s in scores if not s.run.label and s.distances]
    return {
        "runs": len(scores),
        "false_finishes": sum(1 for s in scores if not s.run.label and s.finished),
        "finished_max": max(fin, default=None),
        "finished_median": statistics.median(fin) if fin else None,
        "missed_min": min(miss, default=None),
    }


def flips(a: Sequence[Score], b: Sequence[Score]) -> list[tuple[str, object, object]]:
    return [
        (x.run.name, x.finished, y.finished)
        for x, y in zip(a, b, strict=True)
        if x.finished != y.finished
    ]


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rows", action="store_true", help="print every run")
    args = ap.parse_args(argv)
    runs = list(labelled_runs())
    old, new = score(runs, RING_CENTROID), score(runs, PIECE_CENTRE)
    if args.rows:
        for o, n in zip(old, new, strict=True):
            fmt = lambda s: ",".join(f"{d:.1f}" for d in s.distances) or "-"  # noqa: E731
            print(
                f"{o.run.source:16} {o.run.name:12} label={'fin' if o.run.label else 'miss':4}"
                f" old={o.finished!s:5} [{fmt(o)}]  new={n.finished!s:5} [{fmt(n)}]"
            )
    print("ring centroid:", summary(old))
    print("piece centre: ", summary(new))
    print("verdict flips:", flips(old, new) or "none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
