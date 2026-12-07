"""Four courses with a straight rail from a launch pad, raised or not, into a goal (s55-t10).

    uv run python -m scripts.probe_rails             # build and write, no upload
    uv run python -m scripts.probe_rails --upload    # also upload each case
    uv run python -m scripts.probe_rails --judge     # judge each case's newest saved run

The checker knows nothing of rails or height yet (open unknown #7). These are
the first courses that measure one: a STRAIGHT rail from a STARTER's E port to
the far side of a goal piece, the launch pad on `height` small stackers. The
design is the corpus' commonest launch-pad rail (s55 read-only rail research):
short (2 cells), a drop of 0 to 3, every passive piece's rail end at
`PORT_Y` = 0.27 above its base, and the goal at ground.

- `A`: pad on 2, short rail to a GOAL_BASIN (drop 2).
- `B`: pad on 0, short rail to a GOAL_BASIN (flat).
- `C`: pad on 4, medium rail (3 cells) to a GOAL_BASIN (drop 4).
- `D`: pad on 2, short rail to a CURVE, then a GOAL_RAIL beside it.

A rail end names a retainer (the plate's layer id), the cell local to that
plate, the cell edge (`side_hex_rot`, which faces world direction
(2 - edge) % 6, s52-t9) and the height on that face; the format stores no
length, which is the ends' hex distance (D111).

Output: screenshots/rail_cases/<case>.course and cases.json.

Path: traxgen/scripts/probe_rails.py
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

from traxgen.android import DEFAULT_SCREENSHOT_DIR, placement_of
from traxgen.domain import Course, RailConstructionData, RailConstructionExitIdentifier
from traxgen.hex import HexVector
from traxgen.layout import WorldTile, build_course, owning_plate, world_placements
from traxgen.plates import STANDARD_SQUARE
from traxgen.ring_board import is_buildable, under_toolbar
from traxgen.serializer import serialize_course
from traxgen.types import RailKind, TileKind

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "rail_cases"
PLATES = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)
PORT_Y = 0.27  # a rail end on a ground-port piece, above the piece's base (corpus: every one)
EAST = 0

# What each case should read, declared before its live run (s55-t10's report).
DECLARED: dict[str, str] = {"A": "finished", "B": "any", "C": "finished", "D": "finished"}


def edge(world_dir: int) -> int:
    """The format's cell edge that faces `world_dir` (s52-t9)."""
    return (2 - world_dir) % 6


def rail_end(course: Course, cell: HexVector, world_dir: int) -> RailConstructionExitIdentifier:
    index, local = owning_plate(PLATES, cell)
    layer = course.layer_construction_data[index]
    return RailConstructionExitIdentifier(
        retainer_id=layer.layer_id, cell_local_hex_pos=local,
        side_hex_rot=edge(world_dir), exit_local_pos_y=PORT_Y,
    )


def raised(course: Course, heights: dict[HexVector, int]) -> Course:
    """`course` with each tile in `heights` stood on that many small stackers."""
    layers = []
    for layer in course.layer_construction_data:
        cells = []
        for cell in layer.cell_construction_datas:
            h = heights.get(layer.world_hex_position + cell.local_hex_position, 0)
            if h:
                node = cell.tree_node_data
                data = dataclasses.replace(node.construction_data, height_in_small_stacker=h)
                cell = dataclasses.replace(
                    cell, tree_node_data=dataclasses.replace(node, construction_data=data)
                )
            cells.append(cell)
        layers.append(dataclasses.replace(layer, cell_construction_datas=tuple(cells)))
    return dataclasses.replace(course, layer_construction_data=tuple(layers))


def with_rail(
    tiles: Sequence[WorldTile], heights: dict[HexVector, int], a: HexVector, b: HexVector,
    title: str,
) -> Course:
    """The tiles, raised, with one STRAIGHT rail from `a`'s E side to `b`'s W side."""
    base = raised(
        build_course(plate_world_positions=PLATES, tiles=world_placements(PLATES, tiles),
                     title=title),
        heights,
    )
    rail = RailConstructionData(
        rail_end(base, a, EAST), rail_end(base, b, (EAST + 3) % 6), RailKind.STRAIGHT
    )
    return dataclasses.replace(base, rail_construction_data=(rail,))


def step(cell: HexVector, n: int) -> HexVector:
    for _ in range(n):
        cell = cell.neighbor(EAST)
    return cell


def first_pad(cells_of: Callable[[HexVector], list[HexVector]]) -> HexVector:
    """The first pad (by y, x) whose cells are all buildable and clear of the toolbar."""
    pads = sorted(
        {p + HexVector(y=y, x=x) for p in PLATES for y in range(-6, 1) for x in range(6)},
        key=lambda c: (c.y, c.x),
    )
    for pad in pads:
        if all(is_buildable(PLATES, c) and not under_toolbar(c) for c in cells_of(pad)):
            return pad
    raise LookupError("no room on the board")


@dataclass(frozen=True)
class Case:
    name: str
    tiles: tuple[WorldTile, ...]
    height: int
    span: int
    course: Course


def basin_case(name: str, height: int, span: int) -> Case:
    pad = first_pad(lambda p: [step(p, i) for i in range(span + 1)])
    goal = step(pad, span)
    # The marble enters by world side 3, piece side (3 - 1) % 6 = 2, a way in (D113).
    tiles = ((TileKind.STARTER, pad, 0), (TileKind.GOAL_BASIN, goal, 1))
    course = with_rail(tiles, {pad: height}, pad, goal, f"traxgen-rail-{name}")
    return Case(name, tiles, height, span, course)


def curve_case(name: str, height: int) -> Case:
    pad = first_pad(lambda p: [p, step(p, 1), step(p, 2), step(p, 2).neighbor(1)])
    curve = step(pad, 2)
    goal = curve.neighbor(1)
    # CURVE at rotation 1 entered by world side 3 = piece side 2, leaves by piece 0 =
    # world 1 (NE); a GOAL_RAIL there catches travel NE at rotation 2 (g = d + 1).
    tiles = ((TileKind.STARTER, pad, 0), (TileKind.CURVE, curve, 1), (TileKind.GOAL_RAIL, goal, 2))
    course = with_rail(tiles, {pad: height}, pad, curve, f"traxgen-rail-{name}")
    return Case(name, tiles, height, 2, course)


def build_cases() -> list[Case]:
    return [
        basin_case("A", 2, 2),
        basin_case("B", 0, 2),
        basin_case("C", 4, 3),
        curve_case("D", 2),
    ]


def manifest_row(case: Case, data: bytes) -> dict[str, object]:
    return {
        "name": case.name,
        "file": f"{case.name}.course",
        "sha256": hashlib.sha256(data).hexdigest(),
        "height": case.height,
        "span": case.span,
        "tiles": [[k.name, [c.y, c.x], r] for k, c, r in case.tiles],
    }


def judge(rows: list[dict[str, object]], frames_root: Path) -> list[str]:
    """One line per case: declared, placement, trail verdict, burst, match."""
    from scripts.probe_trail_cases import agrees, newest_run
    from traxgen.android import judge_finish
    from traxgen.parser import parse_course
    from traxgen.trail import decide_finish, judge_trail, trail_layout

    out = []
    for row in rows:
        name, code = str(row["name"]), row.get("code")
        data = (OUT_DIR / str(row["file"])).read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            out.append(f"{name}: course file does not match the manifest's sha256")
            continue
        run = newest_run(frames_root / str(code)) if code else None
        if run is None:
            out.append(f"{name} {code}: no saved run")
            continue
        meta = json.loads((run / "frames.json").read_text())
        if "error" in meta or not meta.get("frames"):
            out.append(f"{name} {code}: no run ({meta.get('error', 'no frames')})")
            continue
        before = (run / "before.png").read_bytes()
        shots = [(run / f"after_{i:02d}.png").read_bytes() for i in range(int(meta["frames"]))]
        trail = judge_trail(before, shots[-1], trail_layout(parse_course(data)))
        burst = judge_finish(before, shots)
        status, source = decide_finish(trail, burst)
        agreed = agrees(DECLARED[name], trail.finished)
        match = {True: "yes", False: "NO", None: "unchecked"}[agreed]
        ends = ", ".join(
            "no trail" if e.end is None else f"{e.distance_px}px h{e.heading}" for e in trail.ends
        )
        out.append(
            f"{name} {code} [{run.name}]: placement {placement_of(meta)}; declared "
            f"{DECLARED[name]}; trail {trail.finished} ({trail.reason}); burst "
            f"{burst.status.value} {burst.peak_sparkles} sparkles; verdict {status.value} "
            f"({source}); ends {ends}; match {match}"
        )
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true")
    parser.add_argument("--judge", action="store_true")
    args = parser.parse_args(argv)
    manifest = OUT_DIR / "cases.json"
    if args.judge:
        for line in judge(json.loads(manifest.read_text()),
                          Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"):
            print(line)
        return 0
    known = {
        r["sha256"]: r["code"]
        for r in (json.loads(manifest.read_text()) if manifest.exists() else [])
        if r.get("code")
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for case in build_cases():
        data = serialize_course(case.course)
        row = manifest_row(case, data)
        if row["sha256"] in known:
            row["code"] = known[row["sha256"]]
        elif args.upload:
            from traxgen.uploader import upload_course_with_retry

            row["code"], _attempts = upload_course_with_retry(data)
        (OUT_DIR / str(row["file"])).write_bytes(data)
        rows.append(row)
        print(f"{case.name}: height {case.height} span {case.span} tiles {row['tiles']} "
              f"sha256 {str(row['sha256'])[:12]} {row.get('code', '')}")
    manifest.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"manifest: {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
