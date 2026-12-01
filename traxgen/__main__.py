"""traxgen's command-line entry point: ``python -m traxgen`` and the ``traxgen`` script.

Phase 1's definition of done names one command --

    python -m traxgen generate --set vertical-starter

-- and until this file existed that command could not run: ``pyproject.toml`` declared
``traxgen = "traxgen.__main__:main"`` from the first commit, and nothing ever placed the
module. The library behind it had been app-certified since 2026-08-07 (share code
``FLW4TMLP5V``); the gap was the wrapper.

This module owns argument parsing and process exit codes and nothing else. Generation
is `traxgen.generator`, validation is `traxgen.validator`, bytes are
`traxgen.serializer`. ``main`` takes its generator as a keyword so a test can hand it
one that returns a known-bad course and exercise the failure path without touching the
real generator -- the same seam `scripts/emulator.py` uses for ``adb``.

``--search`` (standard square only) hands out courses grown by `traxgen.route_search`,
each VALID by the graph checker, and prints the checker's verdict beside the claim.
``--count N`` writes N of them, as ``<stem>-1.course`` .. ``<stem>-N.course`` when N > 1.
``--pieces KIND=N,...`` is the build palette (vision.md's user story): the pieces to
build with, which replace the set's tiles while its plates and structure stay. Every
course is searched and validated against the palette. A kind the search cannot place
yet is named on stderr rather than silently dropped.

Exit codes: 0 wrote the course(s); 1 a course failed strict validation (nothing
written); 2 usage, or an output path that cannot take a course (nothing written);
3 the generator refused to propose a placement, or found fewer routes than asked for
(nothing written) -- distinct from 1 because there is no course to have been invalid.

Path: traxgen/traxgen/__main__.py
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from functools import partial
from pathlib import Path
from types import MappingProxyType
from typing import TextIO

from traxgen.domain import Course
from traxgen.generator import (
    NoBuildablePlacementError,
    UnmodelledGoalKindError,
    generate_minimal,
    generate_multi_plate,
)
from traxgen.graph import ConnectionStatus, start_goal_status
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.plates import STANDARD_SQUARE
from traxgen.route_search import MIDDLE_TRACKS, NoRouteError, generate_routes
from traxgen.serializer import serialize_course
from traxgen.track_graph import check_course
from traxgen.types import TileKind
from traxgen.validator import ValidationError, validate_strict

Generator = Callable[[Inventory], Sequence[Course]]

# The one board the route search runs on: its screen map (D100) is the standard square's.
SEARCH_BOARD = "standard-square"

# The route search's defaults: one course, up to three pieces between launch pad
# and goal (about 2 s; 25,825 VALID routes on the vertical starter set).
DEFAULT_COUNT = 1
DEFAULT_MAX_PIECES = 3

# Only sets the generator has been certified against in the app appear here. Adding a
# set is one entry -- after a render through the harness says the app accepts it.
SETS: Mapping[str, Inventory] = {
    "vertical-starter": PRO_VERTICAL_STARTER_SET,
}

# The board a course is generated onto: the plate world positions, or None for
# `generate_minimal`'s hardcoded single plate. Adding a board is one entry,
# same as `SETS` -- and same rule: it belongs here once the app has accepted a
# course built on it. `single-plate` stays the default so Phase 1's definition
# of done keeps producing the bytes it closed on.
BOARDS: Mapping[str, tuple[tuple[int, int], ...] | None] = {
    "single-plate": None,
    "standard-square": STANDARD_SQUARE,
}

# What each claim means, in one clause, for the line the command prints beside
# its output. The status itself comes from `graph.start_goal_status` -- the
# claim surface -- so the command reports the record rather than forming a
# second opinion about its own course.
CLAIM_NOTES: Mapping[ConnectionStatus, str] = {
    ConnectionStatus.CONNECTED: "this placement is in the rendered record",
    ConnectionStatus.DISCONNECTED: "the record says this placement does not connect",
    ConnectionStatus.UNMEASURED: (
        "no render has tested this placement; render it to find out"
    ),
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="traxgen",
        description="Generate GraviTrax .course files the official app accepts.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="write a .course file for a piece set")
    gen.add_argument(
        "--set",
        required=True,
        choices=sorted(SETS),
        help="the piece set to generate for",
    )
    gen.add_argument(
        "--out",
        type=Path,
        default=None,
        help="output path (default: <set>.course in the current directory)",
    )
    gen.add_argument(
        "--board",
        default="single-plate",
        choices=sorted(BOARDS),
        help="the baseplate arrangement to generate onto (default: single-plate)",
    )
    gen.add_argument(
        "--measured-only",
        action="store_true",
        help=(
            "refuse any placement the rendered record has not measured CONNECTED, "
            "instead of proposing one the connection model predicts"
        ),
    )
    gen.add_argument(
        "--search",
        action="store_true",
        help=(
            "grow courses outward from a launch pad, each VALID by the graph checker "
            f"(needs --board {SEARCH_BOARD})"
        ),
    )
    gen.add_argument(
        "--count",
        type=int,
        default=None,
        help=f"with --search: how many courses to write (default: {DEFAULT_COUNT})",
    )
    gen.add_argument(
        "--max-pieces",
        type=int,
        default=None,
        help=(
            "with --search: most pieces between launch pad and goal "
            f"(default: {DEFAULT_MAX_PIECES})"
        ),
    )
    gen.add_argument(
        "--rails",
        action="store_true",
        help="with --search: also start routes from a raised launch pad down a straight rail",
    )
    gen.add_argument(
        "--levels",
        action="store_true",
        help=("with --search: also start routes on a transparent level, down a drop piece "
              "into a catch"),
    )
    gen.add_argument(
        "--max-rails",
        type=int,
        default=None,
        help="with --rails: most rails per route (default 1); a rail may leave a curve too",
    )
    gen.add_argument(
        "--pieces",
        default=None,
        help=(
            "with --search: the pieces to build with, as KIND=N,... (e.g. "
            "STARTER=1,GOAL_RAIL=1,CURVE=4); replaces the set's tiles"
        ),
    )
    gen.add_argument(
        "--no-validate",
        action="store_true",
        help="skip strict validation before writing (for probing the validator itself)",
    )
    return parser


def _usage_problem(args: argparse.Namespace) -> str | None:
    """Why this flag combination is not a command, or None if it is."""
    if not args.search:
        if (args.count is not None or args.max_pieces is not None or args.pieces is not None
                or args.rails or args.levels):
            return "--count, --max-pieces, --pieces, --rails and --levels need --search"
        return None
    if args.max_rails is not None and not args.rails:
        return "--max-rails needs --rails"
    if args.pieces is not None:
        try:
            parse_pieces(args.pieces)
        except ValueError as exc:
            return f"--pieces: {exc}"
    if args.board != SEARCH_BOARD:
        return f"--search needs --board {SEARCH_BOARD}"
    if args.measured_only:
        return "--search and --measured-only cannot be combined"
    if args.count is not None and args.count < 1:
        return "--count must be at least 1"
    if args.max_pieces is not None and args.max_pieces < 0:
        return "--max-pieces must be at least 0"
    return None


def parse_pieces(text: str) -> dict[TileKind, int]:
    """`KIND=N,KIND=N` as counts.

    A kind named twice, an unknown kind or a count that is not a whole number
    is a ValueError, whose message says which.
    """
    counts: dict[TileKind, int] = {}
    for part in (p.strip() for p in text.split(",")):
        if not part:
            continue
        name, sep, number = part.partition("=")
        name = name.strip().upper()
        if not sep or not number.strip().isdigit():
            raise ValueError(f"{part!r} is not KIND=N")
        try:
            kind = TileKind[name]
        except KeyError:
            raise ValueError(f"no piece called {name}") from None
        if kind in counts:
            raise ValueError(f"{name} named twice")
        counts[kind] = int(number)
    return counts


def palette(base: Inventory, counts: Mapping[TileKind, int]) -> Inventory:
    """`base` with its tiles replaced by `counts`: plates, levels and marbles stay."""
    named = ",".join(f"{k.name}={n}" for k, n in counts.items())
    return replace(
        base,
        name=f"palette {named} on {base.name}",
        tiles=MappingProxyType({k: n for k, n in counts.items() if n > 0}),
    )


# Pieces the search places: the launch pad, the goals and its middle pieces; with
# --levels also the drop pieces and the catch.
SEARCHED = frozenset({TileKind.STARTER, TileKind.GOAL_RAIL, TileKind.GOAL_BASIN, *MIDDLE_TRACKS})
SEARCHED_ON_LEVELS = frozenset({
    TileKind.DROP, TileKind.SPIRAL, TileKind.THREE_ENTRANCE_FUNNEL, TileKind.CATCH,
})


def _single(make: Callable[[Inventory], Course]) -> Generator:
    """A one-course strategy, as a `Generator` that hands back a list."""
    return lambda inventory: [make(inventory)]


def _board_generator(
    board: str, *, measured_only: bool, search: bool, max_pieces: int, count: int,
    rails: bool = False, max_rails: int = 1, levels: bool = False,
) -> Generator:
    """The generator for `board`, with the run's flags already bound."""
    plate_offsets = BOARDS[board]
    if search:
        assert plate_offsets is not None  # _usage_problem refuses search off the square
        return partial(
            generate_routes, plate_offsets=plate_offsets, max_middle=max_pieces, count=count,
            rails=rails, max_rails=max_rails, levels=levels,
        )
    if plate_offsets is None:
        return _single(generate_minimal)
    return _single(
        partial(generate_multi_plate, plate_offsets=plate_offsets, measured_only=measured_only)
    )


def _paths(out: Path, n: int) -> list[Path]:
    """`out` itself for one course; `<stem>-1<suffix>` .. `<stem>-n<suffix>` for more."""
    if n == 1:
        return [out]
    return [out.with_name(f"{out.stem}-{i}{out.suffix}") for i in range(1, n + 1)]


def _unwritable(paths: Sequence[Path]) -> str | None:
    """Why some path cannot take a course, checked before the first write; None if all can."""
    for path in paths:
        if path.is_dir():
            return f"{path} is a directory"
        if not path.parent.is_dir():
            return f"{path.parent} is not a directory"
    return None


def main(
    argv: list[str] | None = None,
    *,
    generate: Generator | None = None,
    stdout: TextIO = sys.stdout,
    stderr: TextIO = sys.stderr,
) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    problem = _usage_problem(args)
    if problem is not None:
        parser.error(problem)

    inventory = SETS[args.set]
    if args.pieces is not None:
        counts = parse_pieces(args.pieces)
        inventory = palette(inventory, counts)
        placed = SEARCHED | (SEARCHED_ON_LEVELS if args.levels else frozenset())
        unused = sorted(k.name for k, n in counts.items() if n and k not in placed)
        if unused:
            print(f"not placed by the search yet: {', '.join(unused)}", file=stderr)
    out: Path = args.out if args.out is not None else Path(f"{args.set}.course")

    # An injected generator wins over `--board`, which is what lets a test hand
    # in a known-bad course without also having to name a board.
    chosen = generate or _board_generator(
        args.board,
        measured_only=args.measured_only,
        search=args.search,
        max_pieces=DEFAULT_MAX_PIECES if args.max_pieces is None else args.max_pieces,
        count=DEFAULT_COUNT if args.count is None else args.count,
        rails=args.rails,
        max_rails=1 if args.max_rails is None else args.max_rails,
        levels=args.levels,
    )
    try:
        courses = chosen(inventory)
    except (NoBuildablePlacementError, UnmodelledGoalKindError, NoRouteError) as exc:
        print(f"refusing to write {out}: {exc}", file=stderr)
        return 3
    # Every course is validated before any is written: a run writes all or nothing.
    if not args.no_validate:
        for course in courses:
            try:
                validate_strict(course, inventory)
            except ValidationError as exc:
                print(f"refusing to write {out}: {len(exc.violations)} validation error(s)",
                      file=stderr)
                for v in exc.violations:
                    print(f"  {v.rule.name}: {v.message}", file=stderr)
                return 1

    # Every target is checked before any is written, for the same reason.
    paths = _paths(out, len(courses))
    reason = _unwritable(paths)
    if reason is not None:
        print(f"refusing to write {out}: {reason}", file=stderr)
        return 2

    for path, course in zip(paths, courses, strict=True):
        payload = serialize_course(course)
        path.write_bytes(payload)
        print(f"wrote {len(payload)} bytes to {path}", file=stdout)
        status = start_goal_status(course)
        claim = "none (no starter/goal pair)" if status is None else (
            f"{status.name} ({CLAIM_NOTES[status]})"
        )
        print(f"claim: {claim}", file=stdout)
        if args.search:
            print(f"checker: {check_course(course).status.name}", file=stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
