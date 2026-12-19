"""Rail boards: many launch pads, each with one STRAIGHT rail to a goal basin (s55-t11).

    uv run python -m scripts.rail_board             # build and write, no upload
    uv run python -m scripts.rail_board --upload    # also upload each board
    uv run python -m scripts.rail_board --judge     # read each test from its board's newest run

s55-t10 showed traxgen's rails play. This measures them widely enough for a
checker rule: rail length (hex distance 2, 3, 4) against drop (small stackers,
pad above goal) up to the rail-spec limits (5, 7, 8; docs/refs/rail-specs.md),
every direction, and a few past the limits or rising. Each test is a launch pad
standing `drop` small stackers above its basin, or the basin above it when
drop is negative; the lower end is at ground. A pad faces its rail with a
port: rotation 0 for even directions, 1 for odd (ports (r + s) % 6 for r in
0, 2, 4; #15). The basin is turned so a way in faces the rail (D113).

Tests on one board sit at least `GAP` cells apart, so the trail reader gives
each pad its own trail (s52-t4). Boards are packed greedily from the board's
top-left and split where the standard square is full. They hold more pads,
goals, rails and stackers than Colby's set: they are for the app, never the
table, and are validated against `BOARD_SET`.

Output: screenshots/rail_board/<board>.course and boards.json.

Path: traxgen/scripts/rail_board.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass, replace
from pathlib import Path
from types import MappingProxyType

from scripts.probe_rails import PLATES, rail_end, raised
from traxgen.android import DEFAULT_SCREENSHOT_DIR, placement_of
from traxgen.domain import Course, RailConstructionData
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory, RailLength
from traxgen.layout import WorldTile, build_course, world_placements
from traxgen.ring_board import hex_distance, is_buildable, under_toolbar
from traxgen.route_search import basin_rotation
from traxgen.serializer import serialize_course
from traxgen.types import RailKind, TileKind

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "rail_board"
GAP = 3  # least hex distance between two tests' cells

BOARD_SET: Inventory = replace(
    PRO_VERTICAL_STARTER_SET,
    name="rail board (app only)",
    tiles=MappingProxyType({
        **PRO_VERTICAL_STARTER_SET.tiles,
        TileKind.STARTER: 20, TileKind.GOAL_BASIN: 20, TileKind.STACKER: 200,
        TileKind.STACKER_SMALL: 20,
    }),
    rails=MappingProxyType({RailKind.STRAIGHT: 40}),
    straight_rail_limits=MappingProxyType(dict.fromkeys(RailLength, 20)),
)


@dataclass(frozen=True)
class Test:
    """One rail: `length` cells from pad to basin in world direction `direction`,
    `drop` small stackers from pad down to basin (negative: the basin is higher)."""

    board: str
    length: int
    drop: int
    direction: int

    @property
    def name(self) -> str:
        return f"L{self.length}d{self.drop}dir{self.direction}"


PLAN: tuple[tuple[str, tuple[tuple[int, int, int], ...]], ...] = (
    ("lengths", tuple((length, drop, 0) for length, drops in
                      ((2, (0, 3, 5)), (3, (0, 4, 7)), (4, (0, 5, 8))) for drop in drops)),
    ("directions", tuple((2, 2, d) for d in (1, 2, 3, 4, 5))),
    ("negatives", ((2, 7, 0), (3, 9, 0), (2, -2, 0))),
    # One past each limit (#40, s55-t19): never played; app-saved courses hold them.
    ("plus_one", ((2, 6, 0), (3, 8, 0), (4, 9, 0))),
)

# Declared before the live run (s55-t11's report): finished, or "any".
def declared(test: Test) -> str:
    if test.board.startswith("plus_one"):
        return "any"
    if test.board.startswith("negatives"):
        return "not finished" if test.drop < 0 else "any"
    return "finished"


def line(pad: HexVector, direction: int, length: int) -> list[HexVector]:
    cells = [pad]
    for _ in range(length):
        cells.append(cells[-1].neighbor(direction))
    return cells


def free_cells() -> list[HexVector]:
    cells = {p + HexVector(y=y, x=x) for p in PLATES for y in range(-6, 1) for x in range(6)}
    return sorted(
        (c for c in cells if is_buildable(PLATES, c) and not under_toolbar(c)),
        key=lambda c: (c.y, c.x),
    )


def pack(tests: list[tuple[int, int, int]], board: str) -> list[list[tuple[Test, HexVector]]]:
    """Each test placed at the first free pad whose line fits, at least GAP from the
    board's other tests; a test that fits nowhere starts the next board."""
    usable = set(free_cells())
    boards: list[list[tuple[Test, HexVector]]] = [[]]
    for length, drop, direction in tests:
        for attempt in range(2):
            taken = [c for t, p in boards[-1] for c in line(p, t.direction, t.length)]
            spot = next(
                (pad for pad in sorted(usable, key=lambda c: (c.y, c.x))
                 if all(c in usable for c in line(pad, direction, length))
                 and all(hex_distance(c, o) >= GAP
                         for c in line(pad, direction, length) for o in taken)),
                None,
            )
            if spot is not None:
                name = f"{board}{len(boards)}"
                boards[-1].append((Test(name, length, drop, direction), spot))
                break
            if attempt == 1 or not boards[-1]:
                raise LookupError(f"no room for {(length, drop, direction)}")
            boards.append([])
    return [[(replace(t, board=f"{board}{i + 1}"), p) for t, p in b] for i, b in enumerate(boards)]


def build_board(name: str, placed: list[tuple[Test, HexVector]]) -> Course:
    tiles: list[WorldTile] = []
    heights: dict[HexVector, int] = {}
    ends: list[tuple[HexVector, HexVector, int]] = []
    for test, pad in placed:
        goal = line(pad, test.direction, test.length)[-1]
        tiles.append((TileKind.STARTER, pad, test.direction % 2))
        tiles.append((TileKind.GOAL_BASIN, goal, basin_rotation(test.direction)))
        if test.drop > 0:
            heights[pad] = test.drop
        elif test.drop < 0:
            heights[goal] = -test.drop
        ends.append((pad, goal, test.direction))
    base = raised(
        build_course(plate_world_positions=PLATES, tiles=world_placements(PLATES, tiles),
                     title=f"traxgen-rail-board-{name}"),
        heights,
    )
    rails = tuple(
        RailConstructionData(rail_end(base, a, d), rail_end(base, b, (d + 3) % 6),
                             RailKind.STRAIGHT)
        for a, b, d in ends
    )
    return replace(base, rail_construction_data=rails)


def build_boards() -> list[tuple[str, list[tuple[Test, HexVector]], Course]]:
    out = []
    for board, tests in PLAN:
        for placed in pack(list(tests), board):
            name = placed[0][0].board
            out.append((name, placed, build_board(name, placed)))
    return out


def judge(rows: list[dict[str, object]], frames_root: Path) -> list[str]:
    """One line per test: where its pad's trail ends, and whether in its own basin."""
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
        out.append(f"{row['name']} {code} [{run.name}]: placement {placement_of(meta)}")
        for test in row["tests"]:  # type: ignore[union-attr]
            pad, goal = tuple(test["pad"]), tuple(test["goal"])
            mine = [e for e in ends if e.pad == f"pad {pad[0]},{pad[1]}"]
            seen = [e for e in mine if e.end is not None]
            if not seen:
                verdict = None
                where = "no trail"
            else:
                verdict = all(e.in_goal and e.goal == goal for e in seen)
                where = "; ".join(f"{e.distance_px}px from {e.goal}" for e in seen)
            want = test["declared"]
            match = (
                "unchecked" if verdict is None
                else "yes" if want == "any" or (verdict is (want == "finished"))
                else "NO"
            )
            word = {None: "unread", True: "finished", False: "not finished"}[verdict]
            out.append(f"  {test['name']}: {word} ({where}); declared {want}; match {match}")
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
        row: dict[str, object] = {
            "name": name, "file": f"{name}.course", "sha256": sha,
            "tests": [
                {"name": t.name, "length": t.length, "drop": t.drop, "direction": t.direction,
                 "pad": [p.y, p.x],
                 "goal": [line(p, t.direction, t.length)[-1].y,
                          line(p, t.direction, t.length)[-1].x],
                 "declared": declared(t)}
                for t, p in placed
            ],
        }
        if sha in known:
            row["code"] = known[sha]
        elif args.upload:
            from traxgen.uploader import upload_course_with_retry

            row["code"], _attempts = upload_course_with_retry(data)
        (OUT_DIR / f"{name}.course").write_bytes(data)
        rows.append(row)
        print(f"{name}: {len(placed)} tests {[t.name for t, _ in placed]} "
              f"sha256 {sha[:12]} {row.get('code', '')}")
    manifest.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"manifest: {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
