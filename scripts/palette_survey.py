"""Which build palettes can the search serve? An offline survey, no renders, no uploads.

    uv run python -m scripts.palette_survey [--seed 0] [--palettes 100] [--depth 3]
                                            [--cap 200] [--rails]

The user story's input is "pieces I want to build with" (vision.md). This draws random
palettes the way the night runner does (`scripts.night.random_palette`) plus a few
hand-picked small ones, runs `route_search.search` on each at deliver's depth (its
`--max-pieces` default, 3) on the standard square, and counts VALID routes. The count
stops at `--cap` routes, so "200" means "200 or more"; a palette is called empty only
when the walk finished with none, never because of the cap. Deliver's own defaults are
the plain search (no rails, no levels); `--rails` adds rails (up to 2 per route).

Empty palettes are grouped by what they lack: no launch pad, no goal piece, or neither
missing and still no VALID route.

The same seed reprints the same table.
"""

from __future__ import annotations

import argparse
import random
import sys
from collections import Counter
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from itertools import islice

from scripts.night import GOALS, random_palette
from traxgen.__main__ import SETS, palette, parse_pieces
from traxgen.boards import STANDARD_SQUARE
from traxgen.route_search import Route, search
from traxgen.types import TileKind

DEFAULT_DEPTH = 3  # deliver's --max-pieces default
DEFAULT_CAP = 200
DEFAULT_PALETTES = 100
DEFAULT_MAX_RAILS = 2

# Hand-picked small palettes: what the smallest build might look like.
HAND_PICKED: tuple[str, ...] = (
    "STARTER=1,GOAL_RAIL=1",
    "STARTER=1,GOAL_BASIN=1",
    "STARTER=1,GOAL_RAIL=1,CURVE=1",
    "STARTER=1,GOAL_RAIL=1,CURVE=2",
    "STARTER=1,GOAL_RAIL=1,CROSS=1",
    "STARTER=1,GOAL_RAIL=1,THREEWAY=1",
    "STARTER=1,GOAL_RAIL=1,SWITCH_LEFT=1",
    "STARTER=1,GOAL_RAIL=1,CANNON=1",
    "STARTER=1,GOAL_BASIN=1,CURVE=3",
    "STARTER=1,CURVE=4,CROSS=2",
    "GOAL_RAIL=1,CURVE=4",
    "STARTER=1,GOAL_RAIL=1,STACKER=4",
)

LACKS_STARTER = "no launch pad"
LACKS_GOAL = "no goal piece"
LACKS_NOTHING = "has a launch pad and a goal, still no VALID route"


@dataclass(frozen=True)
class Row:
    palette: str
    routes: int  # VALID routes counted, up to the cap
    capped: bool  # the count stopped at the cap: "this many or more"
    lacks: str | None  # why it is empty, None when it is not
    middle_routes: int = 0  # VALID routes using at least one middle piece (same cap)

    @property
    def count_text(self) -> str:
        return f"{self.routes}+" if self.capped else str(self.routes)


def lacks_of(palette_text: str) -> str:
    """What an empty palette lacks, from its pieces alone."""
    kinds = {k for k, n in parse_pieces(palette_text).items() if n > 0}
    if TileKind.STARTER not in kinds:
        return LACKS_STARTER
    if not kinds & set(GOALS):
        return LACKS_GOAL
    return LACKS_NOTHING


def count_routes(
    palette_text: str, *, depth: int = DEFAULT_DEPTH, cap: int = DEFAULT_CAP,
    rails: bool = False, max_rails: int = DEFAULT_MAX_RAILS,
    routes_of: Callable[..., Iterable[Route]] = search,
) -> Row:
    """VALID routes for one palette on the standard square, counted up to `cap`.

    The walk is a generator, so stopping at `cap` costs only the routes counted. A
    palette that stops short of `cap` was walked to its end: it is empty for real.
    """
    inventory = palette(SETS["vertical-starter"], parse_pieces(palette_text))
    def walk() -> Iterable[Route]:
        return routes_of(inventory, plate_offsets=STANDARD_SQUARE, max_middle=depth,
                         rails=rails, max_rails=max_rails)

    found = list(islice(walk(), cap))
    capped = len(found) >= cap
    # A pad touching a goal is a course, but it uses none of the palette's middle
    # pieces; count the routes that do, in a walk of their own.
    with_middle = len(list(islice((r for r in walk() if r.middle), cap)))
    return Row(palette_text, len(found), capped,
               lacks_of(palette_text) if not found else None, with_middle)


def draw_palettes(seed: int, n: int) -> Iterator[str]:
    """`n` palettes drawn by the night runner's own `random_palette`, seeded."""
    rng = random.Random(seed)
    for _ in range(n):
        yield random_palette(rng)


SURVEYED_KINDS = (TileKind.STARTER, *GOALS, TileKind.CURVE, TileKind.CROSS, TileKind.THREEWAY,
                  TileKind.SWITCH_LEFT, TileKind.SWITCH_RIGHT, TileKind.CANNON)


def draw_uniform(seed: int, n: int) -> Iterator[str]:
    """`n` palettes where each kind is in or out on a coin flip, 1 to 3 of each kind.
    Not the night runner's draw: it can leave out the launch pad or every goal, which is
    what a person naming "the pieces I want" might do. Never an empty palette."""
    rng = random.Random(f"uniform:{seed}")
    base = SETS["vertical-starter"].tiles
    made = 0
    while made < n:
        counts = {k: rng.randint(1, min(3, base[k])) for k in SURVEYED_KINDS
                  if base.get(k, 0) and rng.random() < 0.5}
        if counts:
            made += 1
            yield ",".join(f"{k.name}={c}" for k, c in counts.items())


def survey(
    palettes: Iterable[str], **kwargs: object,
) -> list[Row]:
    return [count_routes(p, **kwargs) for p in palettes]  # type: ignore[arg-type]


def smallest_serving(rows: Iterable[Row]) -> list[Row]:
    """The palettes that serve a course using a middle piece, fewest pieces first
    (stackers aside)."""
    stackers = {TileKind.STACKER, TileKind.STACKER_SMALL}

    def size(row: Row) -> int:
        return sum(n for k, n in parse_pieces(row.palette).items() if k not in stackers)

    served = [r for r in rows if r.middle_routes]  # a course that uses a middle piece
    if not served:
        return []
    least = min(size(r) for r in served)
    return [r for r in served if size(r) == least]


def report(hand: list[Row], drawn: list[Row], *, depth: int, cap: int, rails: bool) -> str:
    out: list[str] = []
    mode = f"rails up to {DEFAULT_MAX_RAILS}" if rails else "plain (deliver's default)"
    out.append(f"depth {depth} middle pieces, {mode}, counted up to {cap} VALID routes "
               f"per palette (\"N+\" = N or more)")
    out.append("")
    if hand:
        out.append("hand-picked small palettes")
    for r in hand:
        out.append(f"  {r.count_text:>6} ({r.middle_routes:>3} with a middle piece)  {r.palette}"
                   + (f"   [{r.lacks}]" if r.lacks else ""))
    out.append("")
    empty = [r for r in drawn if not r.routes]
    capped = [r for r in drawn if r.capped]
    out.append(f"random palettes (night runner's draw): {len(drawn)}")
    out.append(f"  yield nothing: {len(empty)} ({100 * len(empty) / max(len(drawn), 1):.0f}%)")
    out.append(f"  hit the cap:   {len(capped)}")
    counts = sorted(r.routes for r in drawn)
    if counts:
        out.append(f"  routes per palette: min {counts[0]}, median {counts[len(counts) // 2]}, "
                   f"max {counts[-1]}")
    bare = [r for r in drawn if r.routes and not r.middle_routes]
    out.append(f"  served only by a bare pad-to-goal course (no middle piece): {len(bare)}")
    for why, n in Counter(r.lacks for r in empty).most_common():
        out.append(f"  empty, {why}: {n}")
    for r in empty:
        if r.lacks == LACKS_NOTHING:  # the unexplained ones are the ones worth reading
            out.append(f"    unexplained: {r.palette}")
    small = smallest_serving(drawn + hand)
    if small:
        out.append("")
        out.append("smallest palettes that still yield a course (stackers not counted)")
        for r in small:
            out.append(f"  {r.count_text:>6}  {r.palette}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--palettes", type=int, default=DEFAULT_PALETTES)
    parser.add_argument("--depth", type=int, default=DEFAULT_DEPTH)
    parser.add_argument("--cap", type=int, default=DEFAULT_CAP)
    parser.add_argument("--rails", action="store_true")
    args = parser.parse_args(argv)
    kw = {"depth": args.depth, "cap": args.cap, "rails": args.rails}
    hand = survey(HAND_PICKED, **kw)
    drawn = survey(draw_palettes(args.seed, args.palettes), **kw)
    uniform = survey(draw_uniform(args.seed, args.palettes), **kw)
    print(report(hand, drawn, depth=args.depth, cap=args.cap, rails=args.rails))
    print()
    print(report([], uniform, depth=args.depth, cap=args.cap, rails=args.rails)
          .replace("random palettes (night runner's draw)",
                   "uniform palettes (each kind in or out on a coin flip)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
