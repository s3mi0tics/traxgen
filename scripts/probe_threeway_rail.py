# Path: traxgen/scripts/probe_threeway_rail.py
"""A STRAIGHT rail into each way into a THREEWAY, and out of each way out (s58-t17).

    uv run python -m scripts.probe_threeway_rail             # build and write, no upload
    uv run python -m scripts.probe_threeway_rail --upload    # also upload the board(s)
    uv run python -m scripts.probe_threeway_rail --judge     # read each test from the newest run

20 app-saved courses stop the checker at a rail end on a THREEWAY, the commonest
refusal a piece from Colby's set causes (s58-t10). D124 measured the THREEWAY with
pieces beside it. No run has put a rail on one, so `track_graph.RAIL_PIECES` leaves
it out. The corpus' THREEWAY rails come in by sides 1, 2 and 3, mostly falling 1 to
3, and go out by side 5, mostly 2 cells falling 2.

Each test is one route laid out travelling E from its launch pad, packed onto the
standard square with `rail_landings.pack` (GAP cells apart, so each pad's trail is
its own):

- `control_beside`: pad and THREEWAY side by side at ground, in by 2, out by 5 into
  a GOAL_BASIN. D124's measured case: a run where it misses is no evidence.
- `into_side1`, `2`, `3`, `5`: pad 2 up, a 2-cell rail falling 2 into that side of a
  THREEWAY at ground, whose way out leads into a GOAL_BASIN beside it.
- `out_of_side5`, `2`: pad and THREEWAY side by side 2 up, in by 2 (or 5), and a
  2-cell rail falling 2 from the way out into a GOAL_BASIN at ground.

Every rail falls 2 over 2 cells, inside D123's limit of 5.

Declared before any run, per test, in the manifest's `holds` and `fails`:

- The rule holds (a rail joins a THREEWAY as it joins any piece in RAIL_PIECES): the
  pad's trail ends in its GOAL_BASIN. The checker, with THREEWAY added to
  RAIL_PIECES, calls the test VALID.
- The rule fails (no rail is drawn to a THREEWAY, as none is to a GOAL_RAIL): an
  `into` pad loads no marble and leaves no trail; an `out_of` trail stops at the
  THREEWAY. Neither ends in the basin. The checker, with THREEWAY added to
  RAIL_REFUSED, calls the test INVALID.

The two readings differ in one named cell: the test's GOAL_BASIN (`differs_at`).

Output: screenshots/threeway_rail/<board>.course and boards.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import replace
from pathlib import Path
from types import MappingProxyType

from scripts.rail_landings import Spec, build, pack
from traxgen.android import DEFAULT_SCREENSHOT_DIR, placement_of
from traxgen.domain import Course
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.route_search import basin_rotation
from traxgen.serializer import serialize_course
from traxgen.track_graph import THREEWAY_TRACKS, check_course
from traxgen.types import RailKind, TileKind
from traxgen.validator import validate

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "threeway_rail"
EAST = 0
RAISE = 2  # the raised piece's height, and every rail's fall, in small stackers

Local = tuple[int, int]


def _step(at: Local, direction: int, n: int = 1) -> Local:
    cell = HexVector(y=at[0], x=at[1])
    for _ in range(n):
        cell = cell.neighbor(direction)
    return (cell.y, cell.x)


def _facing_west(side: int) -> tuple[int, int]:
    """The THREEWAY rotation that puts `side` where a marble travelling E comes in,
    and the world direction it then leaves by."""
    rotation = (EAST + 3 - side) % 6
    out = THREEWAY_TRACKS[side]
    assert out is not None
    return rotation, (out + rotation) % 6


def control_beside() -> Spec:
    rotation, leave = _facing_west(2)
    goal = _step((0, 1), leave)
    return Spec(
        "control_beside",
        ((TileKind.STARTER, (0, 0), 0, 0), (TileKind.THREEWAY, (0, 1), rotation, 0),
         (TileKind.GOAL_BASIN, goal, basin_rotation(leave), 0)),
        (),
        "finished",
    )


def into(side: int) -> Spec:
    """Pad RAISE up, a rail falling RAISE into the THREEWAY's `side`, a basin on its way out."""
    rotation, leave = _facing_west(side)
    threeway = (0, 2)
    goal = _step(threeway, leave)
    return Spec(
        f"into_side{side}",
        ((TileKind.STARTER, (0, 0), 0, RAISE), (TileKind.THREEWAY, threeway, rotation, 0),
         (TileKind.GOAL_BASIN, goal, basin_rotation(leave), 0)),
        (((0, 0), threeway, EAST),),
        "any",
    )


def out_of(side_in: int) -> Spec:
    """Pad and THREEWAY RAISE up, in by `side_in`; a rail falling RAISE from the way out."""
    rotation, leave = _facing_west(side_in)
    goal = _step((0, 1), leave, 2)
    return Spec(
        f"out_of_side{THREEWAY_TRACKS[side_in]}",
        ((TileKind.STARTER, (0, 0), 0, RAISE), (TileKind.THREEWAY, (0, 1), rotation, RAISE),
         (TileKind.GOAL_BASIN, goal, basin_rotation(leave), 0)),
        (((0, 1), goal, leave),),
        "any",
    )


SPECS: tuple[Spec, ...] = (
    control_beside(),
    *(into(side) for side in (1, 2, 3, 5)),
    out_of(2),  # out by 5
    out_of(5),  # out by 2
)

# For the app, never the table: one test alone is from Colby's set (the tests check it).
BOARD_SET: Inventory = replace(
    PRO_VERTICAL_STARTER_SET,
    name="threeway rail board (app only)",
    tiles=MappingProxyType({
        **PRO_VERTICAL_STARTER_SET.tiles,
        TileKind.STARTER: len(SPECS), TileKind.THREEWAY: len(SPECS),
        TileKind.GOAL_BASIN: len(SPECS),
    }),
    rails=MappingProxyType({**PRO_VERTICAL_STARTER_SET.rails, RailKind.STRAIGHT: len(SPECS)}),
)


def _cell(pad: HexVector, kind: TileKind, spec: Spec) -> list[int]:
    dy, dx = next(off for k, off, _, _ in spec.tiles if k is kind)
    cell = pad + HexVector(y=dy, x=dx)
    return [cell.y, cell.x]


def readings(spec: Spec, pad: HexVector) -> dict[str, object]:
    """The test's two declared readings, in the board's world cells."""
    p, t, g = [pad.y, pad.x], _cell(pad, TileKind.THREEWAY, spec), _cell(
        pad, TileKind.GOAL_BASIN, spec)
    if spec.name.startswith("into"):
        fails = (f"no trail from pad {p}: the app draws no rail to the THREEWAY at {t}, so the "
                 f"pad loads no marble; or a trail that ends outside the GOAL_BASIN at {g}")
    elif spec.name.startswith("out_of"):
        fails = (f"the trail from pad {p} stops at the THREEWAY at {t} and never reaches the "
                 f"GOAL_BASIN at {g}")
    else:
        fails = f"the trail from pad {p} ends outside the GOAL_BASIN at {g}: the run is no evidence"
    return {
        "name": spec.name, "pad": p, "threeway": t, "goal": g, "differs_at": g,
        "declared": spec.declared,
        "holds": f"the trail from pad {p} ends in the GOAL_BASIN at {g}",
        "fails": fails,
    }


def build_boards() -> list[tuple[str, list[tuple[Spec, HexVector]], Course]]:
    return [
        (f"threeway_rail{i}", placed, build(placed, f"traxgen-threeway-rail-{i}"))
        for i, placed in enumerate(pack(SPECS), 1)
    ]


def errors(course: Course, inventory: Inventory) -> list[str]:
    return [f"{v.rule.name}: {v.message}" for v in validate(course, inventory)
            if v.severity.name == "ERROR"]


def judge_board(
    rows: list[dict[str, object]], out_dir: Path, frames_root: Path
) -> list[str]:
    """One line per test: where its pad's trail ends, and which declared reading that is."""
    from PIL import Image

    from scripts.probe_trail_cases import newest_run
    from traxgen.parser import parse_course
    from traxgen.trail import read, trail_layout

    out = []
    for row in rows:
        code = row.get("code")
        data = (out_dir / str(row["file"])).read_bytes()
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
        played = any(e.end is not None for e in ends)
        out.append(f"{row['name']} {code} [{run.name}]: placement {placement_of(meta)}, "
                   f"burst {meta.get('finish')}")
        for test in row["tests"]:  # type: ignore[union-attr]
            pad, goal = tuple(test["pad"]), tuple(test["goal"])
            seen = [e for e in ends if e.pad == f"pad {pad[0]},{pad[1]}" and e.end is not None]
            if seen:
                done = all(e.in_goal and e.goal == goal for e in seen)
                word = "finished" if done else "not finished"
                reading = "holds" if done else "fails"
                where = "; ".join(f"{e.distance_px}px from {e.goal}" for e in seen)
            else:
                word, where = "no trail", "no trail"
                reading = "fails" if played else "unread (no trail on the board)"
            out.append(f"  {test['name']}: {word} ({where}); reads as: rule {reading}; "
                       f"declared {test['declared']}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true")
    parser.add_argument("--judge", action="store_true")
    args = parser.parse_args(argv)
    manifest = OUT_DIR / "boards.json"
    if args.judge:
        for text in judge_board(json.loads(manifest.read_text()), OUT_DIR,
                                Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"):
            print(text)
        return 0
    known = {r["sha256"]: r["code"] for r in (json.loads(manifest.read_text())
             if manifest.exists() else []) if r.get("code")}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, placed, course in build_boards():
        data = serialize_course(course)
        sha = hashlib.sha256(data).hexdigest()
        tests = []
        for spec, pad in placed:
            alone = check_course(build([(spec, pad)], "alone"))
            tests.append({**readings(spec, pad),
                          "checker": f"{alone.status.name} ({alone.reason})"})
        row: dict[str, object] = {"name": name, "file": f"{name}.course", "sha256": sha,
                                  "errors": errors(course, BOARD_SET), "tests": tests}
        if sha in known:
            row["code"] = known[sha]
        elif args.upload and not row["errors"]:
            from traxgen.uploader import upload_course_with_retry

            row["code"], _attempts = upload_course_with_retry(data)
        (OUT_DIR / str(row["file"])).write_bytes(data)
        rows.append(row)
        print(f"{name}: {[t['name'] for t in tests]} sha256 {sha[:12]} "
              f"errors {row['errors'] or 'none'} {row.get('code', '')}")
    manifest.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"manifest: {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
