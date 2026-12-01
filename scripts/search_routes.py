"""Search for courses the graph checker calls VALID, grown outward from a launch pad (s52-t18).

    uv run python -m scripts.search_routes                 # count, and print the picks
    uv run python -m scripts.search_routes --upload        # also upload the picks

The search itself is `traxgen.route_search` (s54), run here for
PRO_VERTICAL_STARTER_SET on the standard square: CURVE (tracks 0-2, 3-4), CROSS
(1-4, 2-5) and a GOAL_RAIL to end, every route VALID by `check_course` with no
`validate` ERROR. This script counts them, picks a few that between them ride
every track, and writes or uploads those; the checker's verdict is the
prediction their first render tests.

Output: screenshots/ring_board/routes.json -- the picks' tiles, verdicts and codes.

Path: traxgen/scripts/search_routes.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import replace
from types import MappingProxyType

from scripts.ring_board import OUT_DIR
from traxgen.domain import Course
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.plates import STANDARD_SQUARE
from traxgen.route_search import Route, search
from traxgen.route_search import course_of as _course_of
from traxgen.serializer import serialize_course
from traxgen.types import TileKind

# The kinds the route search held when this script was written (s52). The search
# has learned more since (s55-t8); these alone keep the count and the picks,
# whose codes are in routes.json.
S52_KINDS = frozenset({TileKind.STARTER, TileKind.CURVE, TileKind.CROSS, TileKind.GOAL_RAIL})
SEARCH_SET = replace(
    PRO_VERTICAL_STARTER_SET,
    tiles=MappingProxyType(
        {k: n for k, n in PRO_VERTICAL_STARTER_SET.tiles.items() if k in S52_KINDS}
    ),
)


def course_of(route: Route) -> Course:
    """`route` on the standard square: the one-argument form s53's rebuild recipe calls."""
    return _course_of(route, plate_offsets=STANDARD_SQUARE)


def kinds(route: Route) -> tuple[str, ...]:
    """The middle pieces' kind names, in walk order."""
    return tuple(k.name for k, _, _ in route.middle)


def uses_track(route: Route, kind: TileKind, sides: frozenset[int]) -> bool:
    """True if some `kind` in the route is ridden on the track joining `sides` (piece frame)."""
    tiles = route.tiles
    for i in range(1, len(tiles) - 1):
        k, cell, rotation = tiles[i]
        if k is not kind:
            continue
        prev = tiles[i - 1][1]
        travel = next(d for d in range(6) if prev.neighbor(d) == cell)
        if (travel + 3 - rotation) % 6 in sides:
            return True
    return False


def picks(routes: list[Route]) -> dict[str, Route]:
    """A few routes that between them use both curve tracks and the cross, shortest first."""
    by_len = sorted(routes, key=lambda r: (len(r.tiles), r.tiles[0][1].y, r.tiles[0][1].x))
    gentle = frozenset({0, 2})
    sharp = frozenset({3, 4})
    wanted = {
        "gentle_curve": lambda r: kinds(r) == ("CURVE",) and uses_track(r, TileKind.CURVE, gentle),
        "sharp_curve": lambda r: kinds(r) == ("CURVE",) and uses_track(r, TileKind.CURVE, sharp),
        "cross": lambda r: kinds(r) == ("CROSS",),
        "curve_cross_curve": lambda r: kinds(r) == ("CURVE", "CROSS", "CURVE"),
        "longest": lambda r: (
            len(r.middle) == max(len(x.middle) for x in routes)
            and "CROSS" in kinds(r)
            and uses_track(r, TileKind.CURVE, gentle)
            and uses_track(r, TileKind.CURVE, sharp)
        ),
    }
    out: dict[str, Route] = {}
    for name, pred in wanted.items():
        found = next((r for r in by_len if pred(r)), None)
        if found is not None:
            out[name] = found
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--max-middle", type=int, default=5, help="pieces between pad and goal")
    parser.add_argument("--upload", action="store_true", help="upload the picks")
    args = parser.parse_args(argv)

    routes = list(
        search(SEARCH_SET, plate_offsets=STANDARD_SQUARE, max_middle=args.max_middle)
    )
    lengths: dict[int, int] = {}
    for r in routes:
        lengths[len(r.middle)] = lengths.get(len(r.middle), 0) + 1
    by_len = dict(sorted(lengths.items()))
    print(f"VALID routes: {len(routes)}; by pieces between pad and goal: {by_len}")
    rows = []
    for name, route in picks(routes).items():
        data = serialize_course(course_of(route))
        row: dict[str, object] = {
            "name": name,
            "kinds": list(kinds(route)),
            "tiles": [[k.name, [c.y, c.x], r] for k, c, r in route.tiles],
            "checker": "VALID",
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
        if args.upload:
            from traxgen.uploader import upload_course_with_retry

            row["code"], _attempts = upload_course_with_retry(data)
        rows.append(row)
        print(name, row["kinds"], row["tiles"], row.get("code"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "routes.json"
    out.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"manifest: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
