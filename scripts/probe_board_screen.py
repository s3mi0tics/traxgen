"""Probe: where does the app draw each cell of a plate arrangement besides the square? (s55-t49)

    uv run python -m scripts.probe_board_screen build --plates lone --build-only
    uv run python -m scripts.probe_board_screen build --plates lone          # build and upload both
    uv run python -m scripts.probe_board_screen build --plates square --goal-kind GOAL_RAIL
    uv run python -m scripts.probe_board_screen fit lone <with_frames_dir> <without_frames_dir>

`--plates` takes a preset (`lone`, `pair`, `square`) or `y,x;y,x;...` world plate positions.

Why. The trail reader and `ring_board.under_toolbar` work only on the standard
square, because the only cell-to-screen map, `ring_board.STANDARD_SQUARE_SCREEN`,
was fitted there (s46-t3). The camera frames the plates, not the pieces (D100),
so each plate arrangement needs its own map, and one calibration pair measures it.

The pair. `calibration_course` puts GOAL_BASIN tiles on a handful of
well-spread buildable cells, chosen so that no relabelling of them fits an
affine map as well as the true one (`pairing_margin`), plus one STARTER anchor
far from them. The twin has the anchor only, so neither course is an empty
board a load check could take for the build tutorial (D102). Render both
(`probe_finish_frames --link <code>` keeps `before.png`); the basins are where
the two before-play frames differ.

The fit. `fit` diffs the frames, clumps the changed pixels into one group per
basin (reusing `read_ring_board`'s diff and grouping), and least-squares fits
(px, py) = A * (y, x, 1) over every pairing of groups to cells, keeping the
pairing with the smallest RMS residual. Fewer groups than cells is allowed --
a basin under the toolbar shows nothing -- down to `MIN_POINTS`. A group's
centre is the drawn piece's centre, which sits a little above the cell's floor.
`STANDARD_SQUARE_SCREEN` was not fitted that way: its groups were whole rings,
fitted to each ring's centre cell, so the two maps differ (below).

Goal rails (s55-t62). `--goal-kind GOAL_RAIL` puts goal rails on the same cells,
all at `RAIL_ROTATION`, the rotation the ring boards gave the goal on a ring's
side `RAIL_SIDE` (`graph.goal_rotation_for`). It is the control for the basin
square, which fitted up to ~25 px from `STANDARD_SQUARE_SCREEN` (s55-t54).
s55-t62 found most of why offline: that map was fitted to whole rings of five
goals (no goal on the launch pad's side 5), and a ring's pixels centre about a
fifth of a cell step off its centre cell, so the map puts every cell ~18 px
right of and below where a piece standing there is drawn. Real trail ends, in
basins and in goal rails alike, sit near where the basin map puts the cell.
One rotation for every rail keeps each rail's own offset from its cell the same
everywhere, so it moves the fitted map's translation and nothing else.

Validated offline (tests/test_probe_board_screen.py): on frames drawn at
`ring_board.screen_position`, and on the curve ring board's real frames
(TKLKNFJGT3 against 5H5NQ7HT7D), where it reproduces `STANDARD_SQUARE_SCREEN`.

Path: traxgen/scripts/probe_board_screen.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from dataclasses import dataclass
from itertools import permutations
from pathlib import Path

from scripts.read_ring_board import (
    Affine,
    Pixel,
    apply,
    centroid,
    fit_affine,
    goal_pixels,
    groups,
    to_full,
)
from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.domain import Course
from traxgen.graph import goal_rotation_for
from traxgen.hex import HexVector
from traxgen.layout import build_course, world_placements
from traxgen.plates import STANDARD_SQUARE
from traxgen.ring_board import hex_distance, is_buildable
from traxgen.serializer import serialize_course
from traxgen.types import TileKind

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "board_screen"

PRESETS: dict[str, tuple[tuple[int, int], ...]] = {
    "lone": ((0, 0),),
    "pair": ((0, 0), (5, 0)),  # side by side: (5, 0) is a lattice step (plates.py)
    "square": tuple(STANDARD_SQUARE),
}
# Basins per course. Seven leaves room for two hidden under the toolbar.
CALIBRATION_CELLS: int = 7
# Basins at least this far apart, centre to centre: an empty cell between them, so
# their pixel groups stay apart (a cell is ~60 px on screen; the grouping gap 16).
MIN_SPACING: int = 2
# A relabelling of the cells must fit an affine map with an RMS residual of at
# least this many cell steps, or a wrong pairing could fit the frames as well as
# the right one.
MIN_PAIRING_MARGIN: float = 0.5
# Three points fit any affine map exactly; four is the least that can disagree.
MIN_POINTS: int = 4
# Grouping gap, in downscaled (x4) pixels: one basin's pixels join, basins 3 cells apart don't.
BASIN_GAP: int = 4
# The calibration piece kinds, and the goal rail's rotation: the one a ring board
# gave the goal on the ring's side 4 (rotation 5). Of the five ring sides its drawn
# pixels sit nearest `STANDARD_SQUARE_SCREEN`'s cell point (s55-t62, TKLKNFJGT3:
# +0.7 to +4.5 px across, -5.7 to -7.8 px down, at the five rings where it shows).
GOAL_KINDS: tuple[TileKind, ...] = (TileKind.GOAL_BASIN, TileKind.GOAL_RAIL)
RAIL_SIDE: int = 4
RAIL_ROTATION: int = goal_rotation_for(RAIL_SIDE)

Plates = tuple[HexVector, ...]


def parse_plates(spec: str) -> Plates:
    """A preset name, or `y,x;y,x;...`."""
    raw = PRESETS.get(spec)
    if raw is None:
        raw = tuple(tuple(int(v) for v in part.split(",")) for part in spec.split(";"))  # type: ignore[misc]
    return tuple(HexVector(y=y, x=x) for y, x in raw)


def buildable_cells(plates: Plates) -> list[HexVector]:
    """Every buildable world cell, in a fixed order."""
    return sorted(
        {
            c
            for p in plates
            for y in range(-6, 1)
            for x in range(6)
            if is_buildable(plates, c := p + HexVector(y=y, x=x))
        },
        key=lambda c: (c.y, c.x),
    )


def pairing_margin(cells: list[HexVector]) -> float:
    """The smallest RMS residual, in cell steps, of an affine fit of `cells` onto a relabelling
    of themselves; large means only the true pairing fits."""
    best = math.inf
    for order in permutations(range(len(cells))):
        if order == tuple(range(len(cells))):
            continue
        _, rms = fit_affine(cells, [(float(cells[i].y), float(cells[i].x)) for i in order])
        best = min(best, rms)
    return best


def spread_cells(plates: Plates, n: int = CALIBRATION_CELLS) -> list[HexVector]:
    """`n` buildable cells, farthest-point sampled, at least `MIN_SPACING` apart, with a pairing
    margin of `MIN_PAIRING_MARGIN`; tries each seed in order until one gives such a set."""
    candidates = buildable_cells(plates)
    for seed in candidates:
        chosen = [seed]
        while len(chosen) < n:
            far = max(
                candidates, key=lambda c: (min(hex_distance(c, s) for s in chosen), -c.y, -c.x)
            )
            if min(hex_distance(far, s) for s in chosen) < MIN_SPACING:
                break
            chosen.append(far)
        if len(chosen) == n and pairing_margin(chosen) >= MIN_PAIRING_MARGIN:
            return chosen
    raise ValueError(
        f"no {n} cells {MIN_SPACING} apart with a clear pairing on {len(plates)} plate(s)"
    )


def anchor_cell(plates: Plates, cells: list[HexVector]) -> HexVector:
    """The buildable cell farthest from every basin (ties to the first in order)."""
    return max(
        (c for c in buildable_cells(plates) if c not in cells),
        key=lambda c: min(hex_distance(c, s) for s in cells),
    )


@dataclass(frozen=True, slots=True)
class Calibration:
    """Both courses and where their pieces are: the manifest `fit` needs."""

    plates: Plates
    cells: tuple[HexVector, ...]
    anchor: HexVector
    goal_kind: TileKind
    goal_rotation: int
    with_goals: Course
    bare: Course


def calibration_course(
    plate_offsets: tuple[tuple[int, int], ...] | Plates,
    n: int = CALIBRATION_CELLS,
    goal_kind: TileKind = TileKind.GOAL_BASIN,
) -> Calibration:
    """`goal_kind` goals on `n` well-spread cells plus a STARTER anchor; and the anchor-only
    twin. Basins at rotation 0, goal rails at `RAIL_ROTATION`."""
    if goal_kind not in GOAL_KINDS:
        raise ValueError(f"goal kind must be one of {[k.name for k in GOAL_KINDS]}")
    rotation = RAIL_ROTATION if goal_kind is TileKind.GOAL_RAIL else 0
    plates = tuple(
        p if isinstance(p, HexVector) else HexVector(y=p[0], x=p[1]) for p in plate_offsets
    )
    cells = spread_cells(plates, n)
    anchor = anchor_cell(plates, cells)
    if min(hex_distance(anchor, c) for c in cells) < 2:
        raise ValueError(f"no anchor cell clear of the basins on {len(plates)} plate(s)")
    anchor_tile = (TileKind.STARTER, anchor, 0)
    goals = [(goal_kind, c, rotation) for c in cells]
    rail = "-rail" if goal_kind is TileKind.GOAL_RAIL else ""
    title = f"traxgen-board-screen-{len(plates)}p{rail}"
    return Calibration(
        plates=plates,
        cells=tuple(cells),
        anchor=anchor,
        goal_kind=goal_kind,
        goal_rotation=rotation,
        with_goals=build_course(
            plate_world_positions=plates,
            tiles=world_placements(plates, [anchor_tile, *goals]),
            title=title,
        ),
        bare=build_course(
            plate_world_positions=plates,
            tiles=world_placements(plates, [anchor_tile]),
            title=f"{title}-bare",
        ),
    )


@dataclass(frozen=True, slots=True)
class ScreenFit:
    """The map, its RMS residual in full-frame pixels, and each matched cell's group centre."""

    affine: Affine
    rms: float
    matched: tuple[tuple[HexVector, Pixel], ...]
    unmatched: tuple[HexVector, ...]


def fit_points(cells: list[HexVector], found: list[Pixel], drop: int = 0) -> ScreenFit:
    """Best pairing of group centres `found` to `cells` (either may be the longer), then `drop`
    times refit without the worst-fitting pair."""
    k = min(len(cells), len(found))
    if k < MIN_POINTS:
        raise ValueError(f"{k} groups for {len(cells)} cells; a fit needs {MIN_POINTS}")
    found = found[:k] if len(found) > len(cells) else found
    best: tuple[float, Affine, list[tuple[HexVector, Pixel]]] | None = None
    for order in permutations(range(len(cells)), len(found)):
        pairs = [(cells[c], found[i]) for i, c in enumerate(order)]
        affine, rms = fit_affine([c for c, _ in pairs], [p for _, p in pairs])
        if best is None or rms < best[0]:
            best = (rms, affine, pairs)
    assert best is not None
    rms, affine, pairs = best
    for _ in range(drop):
        if len(pairs) <= MIN_POINTS:
            break
        worst = max(pairs, key=lambda cp: math.dist(apply(affine, cp[0]), cp[1]))
        pairs = [cp for cp in pairs if cp is not worst]
        affine, rms = fit_affine([c for c, _ in pairs], [p for _, p in pairs])
    used = {c for c, _ in pairs}
    return ScreenFit(affine, rms, tuple(pairs), tuple(c for c in cells if c not in used))


def fit(
    with_goals_png: Path,
    without_goals_png: Path,
    cells: list[HexVector],
    *,
    gap: int = BASIN_GAP,
    drop: int = 0,
) -> ScreenFit:
    """The cell-to-screen map from a frame with the calibration pieces and one without them."""
    pixels = goal_pixels(with_goals_png, without_goals_png)
    found = sorted(groups(pixels, gap), key=len, reverse=True)[: len(cells)]
    return fit_points(cells, [to_full(centroid(g)) for g in found], drop)


def map_disagreement(a: Affine, b: Affine, cells: list[HexVector]) -> float:
    """The largest distance, in pixels, between where two maps put any of `cells`."""
    return max(math.dist(apply(a, c), apply(b, c)) for c in cells)


def _write(name: str, cal: Calibration, upload: bool) -> dict[str, object]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, object] = {
        "plates": [[p.y, p.x] for p in cal.plates],
        "cells": [[c.y, c.x] for c in cal.cells],
        "anchor": [cal.anchor.y, cal.anchor.x],
        "goal_kind": cal.goal_kind.name,
        "goal_rotation": cal.goal_rotation,
    }
    for key, course, suffix in (("with_goals", cal.with_goals, ""), ("bare", cal.bare, "-bare")):
        data = serialize_course(course)
        path = OUT_DIR / f"{name}{suffix}.course"
        path.write_bytes(data)
        entry: dict[str, object] = {
            "file": str(path),
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
        if upload:
            from traxgen.uploader import upload_course_with_retry

            entry["code"], _attempts = upload_course_with_retry(data)
        manifest[key] = entry
    (OUT_DIR / f"{name}.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build", help="write (and upload) the calibration pair")
    b.add_argument("--plates", required=True, help="lone, pair, square, or y,x;y,x;...")
    b.add_argument("--name", help="output name (default: the --plates value)")
    b.add_argument("--cells", type=int, default=CALIBRATION_CELLS)
    b.add_argument("--build-only", action="store_true", help="no upload")
    b.add_argument(
        "--goal-kind",
        choices=[k.name for k in GOAL_KINDS],
        default=TileKind.GOAL_BASIN.name,
        help=f"calibration piece; GOAL_RAIL is placed at rotation {RAIL_ROTATION}",
    )
    f = sub.add_parser("fit", help="fit the map from the two renders' frame folders")
    f.add_argument("name")
    f.add_argument(
        "with_frames", type=Path, help="frame folder (before.png) of the course with basins"
    )
    f.add_argument("without_frames", type=Path, help="frame folder of the bare twin")
    f.add_argument("--gap", type=int, default=BASIN_GAP)
    f.add_argument("--drop", type=int, default=0, help="refit without the N worst-fitting groups")
    args = parser.parse_args(argv)

    if args.command == "build":
        kind = TileKind[args.goal_kind]
        rail = "-rail" if kind is TileKind.GOAL_RAIL else ""
        name = args.name or args.plates.replace(";", "_").replace(",", ".") + rail
        cal = calibration_course(parse_plates(args.plates), args.cells, kind)
        manifest = _write(name, cal, upload=not args.build_only)
        print(f"plates {manifest['plates']}")
        print(
            f"{kind.name} r{cal.goal_rotation} at {manifest['cells']}  anchor {manifest['anchor']}"
        )
        for key in ("with_goals", "bare"):
            entry = manifest[key]
            print(f"{key}: {entry['file']} {entry['bytes']} B code={entry.get('code')}")  # type: ignore[index]
        print(f"manifest: {OUT_DIR / f'{name}.json'}")
        return 0

    manifest = json.loads((OUT_DIR / f"{args.name}.json").read_text())
    cells = [HexVector(*c) for c in manifest["cells"]]
    result = fit(
        args.with_frames / "before.png",
        args.without_frames / "before.png",
        cells,
        gap=args.gap,
        drop=args.drop,
    )
    (a, b_, c), (d, e, f_) = result.affine
    print(f"map: (({a:.2f}, {b_:.2f}, {c:.2f}), ({d:.2f}, {e:.2f}, {f_:.2f}))")
    print(f"rms residual: {result.rms:.2f} px over {len(result.matched)} of {len(cells)} cells")
    for cell, px in result.matched:
        off = math.dist(apply(result.affine, cell), px)
        print(f"  cell ({cell.y}, {cell.x}) -> ({px[0]:.0f}, {px[1]:.0f}), off {off:.1f} px")
    for cell in result.unmatched:
        print(f"  cell ({cell.y}, {cell.x}) not matched (hidden or dropped)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
