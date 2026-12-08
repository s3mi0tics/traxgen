"""Probe #31: does a marble entering a switch by side 2 flip its lever? (s58-t13)

    uv run python -m scripts.probe_switch_side2            # build and write, no upload
    uv run python -m scripts.probe_switch_side2 --upload   # also upload both boards

Side 2 is where a switch's branches 0 and 4 meet (D103). One marble entering
there leaves `SWITCH_LEFT` by 4 and `SWITCH_RIGHT` by 0 (s48-t3). A marble
entering by a branch flips the lever (s48-t4); one entering by side 2 is not
measured. Here two marbles enter one switch by side 2, one after the other.
Only one cell touches side 2, so a THREEWAY there merges two routes: it takes
a marble in by its sides 1, 2 or 3 and lets it out by 5 (D124), into the
switch. One launch pad sits beside the THREEWAY; the other sits at the end of
`RUN` X-intersections, so its marble arrives second (s48-t4: three keeps the
order, six loses the marble). If the first marble flips the lever, the second
leaves by the other branch; if not, by the same one. Each pair has a control
beside it on its board, the far pad alone, which must leave by the first
marble's branch, or the pair says nothing about the lever.

One board per switch kind, because four tests do not fit on the standard
square with room for the marbles to leave. Each board answers #31 on its own.
No goals: the boards are read from trails through `STANDARD_SQUARE_SCREEN`
(D100). Every switch is at rotation 0, so its piece sides are world sides.
Output: screenshots/switch_side2/<board>.course and boards.json, with each
test's two readings declared before any run.

Path: traxgen/scripts/probe_switch_side2.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from scripts.probe_switch_flip import check_pads, starter_rotation_facing
from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.hex import HexVector
from traxgen.layout import TilePlacement, build_course, owning_plate
from traxgen.plates import STANDARD_SQUARE
from traxgen.ring_board import hex_distance, is_buildable, under_toolbar
from traxgen.serializer import serialize_course
from traxgen.track_graph import (
    CROSS_TRACKS,
    SWITCH_LEFT_TRACKS,
    SWITCH_RIGHT_TRACKS,
    THREEWAY_TRACKS,
)
from traxgen.types import TileKind

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "switch_side2"
MANIFEST = OUT_DIR / "boards.json"
PLATES = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)

STEM = 2  # the switch side where its branches meet (D103)
BRANCHES = (0, 4)
THREEWAY_OUT = 5
NEAR_SIDE = 2  # the THREEWAY side the near pad feeds: straight through to its side 5
FAR_SIDE = 3  # the THREEWAY side the run of X-intersections feeds
RUN = 3  # X-intersections before the far pad (s48-t4)
SPACING = 3  # least hex distance between two tests' cells, exits included
EXIT_CELLS = 2  # cells kept clear beyond each branch, where a leaving marble rolls
SWITCH_TRACKS = {
    TileKind.SWITCH_LEFT: SWITCH_LEFT_TRACKS, TileKind.SWITCH_RIGHT: SWITCH_RIGHT_TRACKS,
}

Placed = list[tuple[TileKind, HexVector, int]]


@dataclass(frozen=True)
class Test:
    name: str
    kind: TileKind
    near: bool  # a pad beside the THREEWAY, whose marble reaches the switch first

    @property
    def first_exit(self) -> int:
        """The branch a lone marble in by side 2 leaves by (s48-t3)."""
        side = SWITCH_TRACKS[self.kind][STEM]
        assert side in BRANCHES
        return side

    @property
    def other_exit(self) -> int:
        return next(b for b in BRANCHES if b != self.first_exit)

    def exits(self, flips: bool) -> list[int]:
        """The branches the marbles leave by, in order, if a side-2 entry flips the lever or not."""
        if not self.near:
            return [self.first_exit]
        return [self.first_exit, self.other_exit if flips else self.first_exit]


BOARDS: dict[str, tuple[Test, ...]] = {
    "left": (Test("left_pair", TileKind.SWITCH_LEFT, True),
             Test("left_far_only", TileKind.SWITCH_LEFT, False)),
    "right": (Test("right_pair", TileKind.SWITCH_RIGHT, True),
              Test("right_far_only", TileKind.SWITCH_RIGHT, False)),
}


def cross_rotation(along: int) -> int:
    """The lowest rotation laying one of the X-intersection's tracks (D099) on world sides
    `along` and `along + 3`."""
    return min(r for r in range(6) if CROSS_TRACKS.get((along - r) % 6) == (along + 3 - r) % 6)


def tiles_for(test: Test, switch: HexVector) -> Placed:
    """The switch at rotation 0; a THREEWAY on its side 2, out side facing it; the pads."""
    threeway = switch.neighbor(STEM)
    t_rot = ((STEM + 3) - THREEWAY_OUT) % 6  # its side 5 faces the switch's side 2
    assert THREEWAY_TRACKS[NEAR_SIDE] == THREEWAY_TRACKS[FAR_SIDE] == THREEWAY_OUT
    placed: Placed = [(test.kind, switch, 0), (TileKind.THREEWAY, threeway, t_rot)]
    if test.near:
        pad = threeway.neighbor((NEAR_SIDE + t_rot) % 6)
        placed.append((TileKind.STARTER, pad, starter_rotation_facing(pad.direction_to(threeway))))
    along = (FAR_SIDE + t_rot) % 6
    cell = threeway
    for _ in range(RUN):
        cell = cell.neighbor(along)
        placed.append((TileKind.CROSS, cell, cross_rotation(along)))
    pad = cell.neighbor(along)
    placed.append((TileKind.STARTER, pad, starter_rotation_facing(pad.direction_to(cell))))
    return placed


def exit_cells(switch: HexVector) -> list[HexVector]:
    """The cells beyond each branch, where a marble leaving the switch rolls onto the plate."""
    out = []
    for branch in BRANCHES:
        cell = switch
        for _ in range(EXIT_CELLS):
            cell = cell.neighbor(branch)
            out.append(cell)
    return out


def layout(tests: tuple[Test, ...]) -> list[tuple[Test, HexVector, Placed]]:
    """Each test at the first switch cell (by y, x) where its tiles are buildable, its exits are
    on a plate, nothing is under the toolbar, and it keeps SPACING from the tests before it."""
    candidates = sorted(
        {p + HexVector(y=y, x=x) for p in PLATES for y in range(-6, 1) for x in range(6)},
        key=lambda c: (c.y, c.x),
    )
    out: list[tuple[Test, HexVector, Placed]] = []
    taken: list[HexVector] = []
    for test in tests:
        for switch in candidates:
            placed = tiles_for(test, switch)
            cells = [c for _, c, _ in placed]
            exits = exit_cells(switch)
            if not all(is_buildable(PLATES, c) and not under_toolbar(c) for c in cells):
                continue
            if any(c in cells for c in exits) or not all(
                owning_plate(PLATES, c) is not None and not under_toolbar(c) for c in exits
            ):
                continue
            if any(hex_distance(c, t) < SPACING for c in cells + exits for t in taken):
                continue
            check_pads(placed)
            out.append((test, switch, placed))
            taken += cells + exits
            break
        else:
            raise LookupError(f"no room for {test.name}")
    return out


def build_board(name: str) -> tuple[bytes, list[tuple[Test, HexVector, Placed]]]:
    """One board's bytes and its tests."""
    tests = layout(BOARDS[name])
    tiles = []
    for _, _, placed in tests:
        for kind, cell, rotation in placed:
            owner = owning_plate(PLATES, cell)
            assert owner is not None
            tiles.append(TilePlacement(kind, owner[0], owner[1], rotation))
    course = build_course(
        plate_world_positions=PLATES, tiles=tiles, title=f"traxgen-switch-side2-{name}"
    )
    return serialize_course(course), tests


def reading(test: Test, switch: HexVector, flips: bool) -> str:
    """What the frames show under one answer, in words."""
    exits = test.exits(flips)
    cell = switch.neighbor(test.other_exit)
    if len(exits) == 1:
        return (f"the far pad's lone marble leaves by side {exits[0]}; no trail into "
                f"({cell.y}, {cell.x})")
    first, second = exits
    into = (f"a trail into ({cell.y}, {cell.x})" if second != first
            else f"no trail into ({cell.y}, {cell.x})")
    return (f"the near marble leaves by side {first}, then the far marble by side {second}: "
            f"{into}")


def board_row(name: str, data: bytes, tests: list[tuple[Test, HexVector, Placed]]) -> dict:
    """One board's record: its bytes, and per test its cells and both answers' readings."""
    rows = []
    for test, switch, placed in tests:
        watch = switch.neighbor(test.other_exit)
        rows.append({
            "name": test.name,
            "kind": test.kind.name,
            "switch": [switch.y, switch.x],
            "tiles": [[k.name, [c.y, c.x], r] for k, c, r in placed],
            "watch_cell": [watch.y, watch.x],
            "exits_if_flip": test.exits(True),
            "exits_if_no_flip": test.exits(False),
            "if_flip": reading(test, switch, True),
            "if_no_flip": reading(test, switch, False),
        })
    return {
        "board": name,
        "file": f"{name}.course",
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "run": RUN,
        "tests": rows,
    }


MANIFEST_NOTES = {
    "question": "#31: does a marble entering a switch by side 2 flip its lever?",
    "neither": (
        "a pair's second marble stops in the switch, or a control leaves by the other branch: "
        "that board does not answer #31; say which"
    ),
    "order": (
        "the near marble must reach the switch first (mid-run frames); if the far one is "
        "first, the pair reads 'order wrong', not an answer"
    ),
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true", help="upload each board (two uploads)")
    args = parser.parse_args(argv)

    old = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    known = {b["sha256"]: b["code"] for b in old.get("boards", []) if b.get("code")}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    boards = []
    for name in BOARDS:
        data, tests = build_board(name)
        row = board_row(name, data, tests)
        if row["sha256"] in known:
            row["code"] = known[row["sha256"]]
        elif args.upload:
            from traxgen.uploader import upload_course_with_retry

            row["code"], _attempts = upload_course_with_retry(data)
        (OUT_DIR / row["file"]).write_bytes(data)
        boards.append(row)
        for t in row["tests"]:
            print(f"{t['name']}: switch {t['switch']}; flip: {t['if_flip']}; "
                  f"no flip: {t['if_no_flip']}")
        print(f"{name}: {len(data)} B sha256 {row['sha256'][:12]} code {row.get('code', '-')}")
    MANIFEST.write_text(json.dumps({**MANIFEST_NOTES, "boards": boards}, indent=2) + "\n")
    print(f"manifest: {MANIFEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
