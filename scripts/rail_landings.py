"""Rails into every piece, and rails leaving a piece other than the launch pad (s55-t15).

    uv run python -m scripts.rail_landings             # build and write, no upload
    uv run python -m scripts.rail_landings --upload    # also upload the board(s)
    uv run python -m scripts.rail_landings --judge     # read each test from the newest run

s55-t10 and t11 played rails from a launch pad into a GOAL_BASIN and a CURVE.
Each test here is one route, laid out travelling E from its launch pad, packed
onto the standard square with `rail_board.pack`'s spacing (GAP cells apart):

- `into_goal_rail`: pad 2 up, short rail, GOAL_RAIL turned to catch it.
- `into_cross`, `into_switch_left`, `into_switch_right`: pad 2 up, short rail,
  the piece, then a GOAL_BASIN on its way out.
- `out_of_curve`: pad and CURVE side by side, both 4 up; a short rail drops 4
  from the curve's way out to a GOAL_BASIN.
- `flat_between`: pad and CURVE at ground; a flat short rail from the curve to
  a GOAL_BASIN.

Output: screenshots/rail_landings/<board>.course and boards.json.

Path: traxgen/scripts/rail_landings.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass, replace
from pathlib import Path

from scripts.probe_rails import PLATES, rail_end, raised
from scripts.rail_board import GAP, free_cells
from traxgen.android import DEFAULT_SCREENSHOT_DIR, placement_of
from traxgen.domain import Course, RailConstructionData
from traxgen.graph import goal_rotation_for
from traxgen.hex import HexVector
from traxgen.layout import WorldTile, build_course, world_placements
from traxgen.ring_board import hex_distance
from traxgen.route_search import MIDDLE_TRACKS, _steps, basin_rotation
from traxgen.serializer import serialize_course
from traxgen.track_graph import check_course
from traxgen.types import RailKind, TileKind

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "rail_landings"
EAST = 0

# A test in a local frame: the pad at (0, 0), travel E. Tiles as (kind, offset
# (y, x), rotation, height); rails as (from offset, to offset, world direction).
Local = tuple[int, int]


@dataclass(frozen=True)
class Spec:
    name: str
    tiles: tuple[tuple[TileKind, Local, int, int], ...]
    rails: tuple[tuple[Local, Local, int], ...]
    declared: str


def _e(n: int) -> Local:
    return (0, n)


def _after(kind: TileKind, at: Local) -> tuple[int, Local, int]:
    """The rotation for `kind` entered travelling E, where it sends the marble, and that cell."""
    rotation, leave = next(_steps(MIDDLE_TRACKS[kind], EAST))
    cell = HexVector(y=at[0], x=at[1]).neighbor(leave)
    return rotation, (cell.y, cell.x), leave


def into(kind: TileKind) -> Spec:
    rotation, goal, leave = _after(kind, _e(2))
    return Spec(
        f"into_{kind.name.lower()}",
        ((TileKind.STARTER, (0, 0), 0, 2), (kind, _e(2), rotation, 0),
         (TileKind.GOAL_BASIN, goal, basin_rotation(leave), 0)),
        (((0, 0), _e(2), EAST),),
        "finished",
    )


def out_of_curve(name: str, height: int) -> Spec:
    rotation, _, leave = _after(TileKind.CURVE, _e(1))
    start = HexVector(y=0, x=1)
    far = start.neighbor(leave).neighbor(leave)
    return Spec(
        name,
        ((TileKind.STARTER, (0, 0), 0, height), (TileKind.CURVE, _e(1), rotation, height),
         (TileKind.GOAL_BASIN, (far.y, far.x), basin_rotation(leave), 0)),
        ((_e(1), (far.y, far.x), leave),),
        "finished",
    )


SPECS: tuple[Spec, ...] = (
    Spec("into_goal_rail",
         ((TileKind.STARTER, (0, 0), 0, 2),
          (TileKind.GOAL_RAIL, _e(2), goal_rotation_for(EAST), 0)),
         (((0, 0), _e(2), EAST),), "any"),
    into(TileKind.CROSS),
    into(TileKind.SWITCH_LEFT),
    into(TileKind.SWITCH_RIGHT),
    out_of_curve("out_of_curve", 4),
    out_of_curve("flat_between", 0),
)


def cells_of(spec: Spec, pad: HexVector) -> list[HexVector]:
    """Every cell the test uses, rails' cells included, placed with its pad at `pad`."""
    out = [pad + HexVector(y=dy, x=dx) for _, (dy, dx), _, _ in spec.tiles]
    for (ay, ax), (by, bx), d in spec.rails:
        cell = pad + HexVector(y=ay, x=ax)
        end = pad + HexVector(y=by, x=bx)
        while cell != end:
            cell = cell.neighbor(d)
            out.append(cell)
    return out


def pack(specs: tuple[Spec, ...]) -> list[list[tuple[Spec, HexVector]]]:
    usable = set(free_cells())
    boards: list[list[tuple[Spec, HexVector]]] = [[]]
    for spec in specs:
        for attempt in range(2):
            taken = [c for s, p in boards[-1] for c in cells_of(s, p)]
            spot = next(
                (pad for pad in sorted(usable, key=lambda c: (c.y, c.x))
                 if all(c in usable for c in cells_of(spec, pad))
                 and all(hex_distance(c, o) >= GAP for c in cells_of(spec, pad) for o in taken)),
                None,
            )
            if spot is not None:
                boards[-1].append((spec, spot))
                break
            if attempt == 1 or not boards[-1]:
                raise LookupError(f"no room for {spec.name}")
            boards.append([])
    return boards


def build(placed: list[tuple[Spec, HexVector]], title: str) -> Course:
    tiles: list[WorldTile] = []
    heights: dict[HexVector, int] = {}
    ends: list[tuple[HexVector, HexVector, int]] = []
    for spec, pad in placed:
        for kind, (dy, dx), rotation, height in spec.tiles:
            cell = pad + HexVector(y=dy, x=dx)
            tiles.append((kind, cell, rotation))
            if height:
                heights[cell] = height
        for (ay, ax), (by, bx), d in spec.rails:
            ends.append((pad + HexVector(y=ay, x=ax), pad + HexVector(y=by, x=bx), d))
    base = raised(
        build_course(plate_world_positions=PLATES, tiles=world_placements(PLATES, tiles),
                     title=title),
        heights,
    )
    rails = tuple(
        RailConstructionData(rail_end(base, a, d), rail_end(base, b, (d + 3) % 6),
                             RailKind.STRAIGHT)
        for a, b, d in ends
    )
    return replace(base, rail_construction_data=rails)


def build_boards() -> list[tuple[str, list[tuple[Spec, HexVector]], Course]]:
    return [
        (f"landings{i}", placed, build(placed, f"traxgen-rail-landings-{i}"))
        for i, placed in enumerate(pack(SPECS), 1)
    ]


def judge(rows: list[dict[str, object]], frames_root: Path) -> list[str]:
    from PIL import Image

    from scripts.probe_trail_cases import newest_run
    from traxgen.parser import parse_course
    from traxgen.trail import read, trail_layout

    out = []
    for row in rows:
        code = row.get("code")
        data = (OUT_DIR / str(row["file"])).read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            out.append(f"{row['name']}: course file does not match the manifest")
            continue
        run = newest_run(frames_root / str(code)) if code else None
        meta = json.loads((run / "frames.json").read_text()) if run else {}
        if run is None or "error" in meta or not meta.get("frames"):
            out.append(f"{row['name']} {code}: no run ({meta.get('error', 'no frames')})")
            continue
        layout = trail_layout(parse_course(data))
        before = Image.open(run / "before.png")
        last = Image.open(run / f"after_{int(meta['frames']) - 1:02d}.png")
        ends = read(before, last, layout.pads, layout.goals, layout.heights, basins=layout.basins)
        catch = dict(layout.catches)
        out.append(f"{row['name']} {code} [{run.name}]: placement {placement_of(meta)}")
        for test in row["tests"]:  # type: ignore[union-attr]
            pad, goal = tuple(test["pad"]), tuple(test["goal"])
            seen = [e for e in ends if e.pad == f"pad {pad[0]},{pad[1]}" and e.end is not None]
            if not seen:
                verdict, where = None, "no trail"
            else:
                verdict = all(
                    e.in_goal and e.goal == goal and (goal not in catch or e.heading == catch[goal])
                    for e in seen
                )
                where = "; ".join(f"{e.distance_px}px h{e.heading} from {e.goal}" for e in seen)
            word = {None: "unread", True: "finished", False: "not finished"}[verdict]
            want = test["declared"]
            match = ("unchecked" if verdict is None else "yes" if want == "any"
                     or verdict is (want == "finished") else "NO")
            out.append(f"  {test['name']}: {word} ({where}); checker {test['checker']}; "
                       f"declared {want}; match {match}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true")
    parser.add_argument("--judge", action="store_true")
    args = parser.parse_args(argv)
    manifest = OUT_DIR / "boards.json"
    if args.judge:
        for text in judge(json.loads(manifest.read_text()),
                          Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"):
            print(text)
        return 0
    known = {
        r["sha256"]: r["code"]
        for r in (json.loads(manifest.read_text()) if manifest.exists() else [])
        if r.get("code")
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, placed, course in build_boards():
        data = serialize_course(course)
        sha = hashlib.sha256(data).hexdigest()
        tests = []
        for spec, pad in placed:
            goal_off = next(off for k, off, _, _ in spec.tiles
                            if k in (TileKind.GOAL_RAIL, TileKind.GOAL_BASIN))
            goal = pad + HexVector(y=goal_off[0], x=goal_off[1])
            alone = check_course(build([(spec, pad)], "alone"))
            tests.append({"name": spec.name, "pad": [pad.y, pad.x], "goal": [goal.y, goal.x],
                          "declared": spec.declared,
                          "checker": f"{alone.status.name} ({alone.reason})"})
        row: dict[str, object] = {"name": name, "file": f"{name}.course", "sha256": sha,
                                  "tests": tests}
        if sha in known:
            row["code"] = known[sha]
        elif args.upload:
            from traxgen.uploader import upload_course_with_retry

            row["code"], _attempts = upload_course_with_retry(data)
        (OUT_DIR / f"{name}.course").write_bytes(data)
        rows.append(row)
        print(f"{name}: {[t['name'] + ' ' + t['checker'] for t in tests]} "
              f"sha256 {sha[:12]} {row.get('code', '')}")
    manifest.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"manifest: {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
